import json,sys,collections,re,math,os,hashlib,time,subprocess,io,csv,zipfile,random,urllib.parse
from pathlib import Path
def get(url):
    cache=Path('.cache');cache.mkdir(exist_ok=True)
    f=cache/hashlib.sha256(url.encode()).hexdigest()
    if not f.exists():
        data=subprocess.check_output(['curl','--fail','-LsS','--max-time','120','--retry','3',url])
        if len(data)<10: raise ValueError('Empty response at '+url)
        f.write_bytes(data)
    return f.read_bytes()
def summarise(input_label,pulled,reasons,rows,cols,source,method,scope,sort,actions,headline,summary,extra=''):
    assert len(rows)>=10 and len(actions)==3 and len(rows)==len(set(r[0] for r in rows))
    assert all(len(r)==len(cols) and all(str(v).strip() for v in r) for r in rows)
    assert pulled==sum(reasons.values())+len(rows),(pulled,dict(reasons),len(rows))
    dest=Path('.')
    with open('data.csv','w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f);writer.writerow(cols);writer.writerows(rows)
    sample=random.Random(161226).sample(list(enumerate(rows,1)),10)
    report=[input_label+' pulled: '+str(pulled),'Ranked rows kept: '+str(len(rows)),'Removed or consolidated (first applicable reason):']+['  '+k+': '+str(v) for k,v in reasons.items()]
    report+=['',extra,'Ranking: '+sort,'Method: '+method,'Limits: '+scope,'','10 random ranked rows, without replacement. Python seed 161226.','Rank | '+' | '.join(cols)]
    report.extend(' | '.join(map(str,[i]+list(r))) for i,r in sample)
    report+=['','Sources']+[a+' '+b for a,b in source]
    Path('quality-report.txt').write_text('\n'.join(report)+'\n')
    print('\n'.join(report[:3]),headline,summary,sep='\n')
    Path('analysis.json').write_text(json.dumps(dict(label=input_label,pulled=pulled,reasons=reasons,cols=cols,source=source,method=method,scope=scope,sort=sort,actions=actions,headline=headline,summary=summary,extra=extra,sample=sample),ensure_ascii=False))
query='https://clinicaltrials.gov/api/v2/studies?query.term=%28%22home%22+OR+%22telerehabilitation%22%29+AND+%28%22upper+limb%22+OR+%22upper+extremity%22+OR+%22hand%22%29&countTotal=true&pageSize=1000&fields=NCTId%2CBriefTitle%2CCondition%2CInterventionName%2CInterventionType%2CStudyType%2CPhase%2COverallStatus%2CLeadSponsorName%2CStartDate%2CEnrollmentCount%2CEnrollmentType%2CPrimaryCompletionDate%2CPrimaryCompletionDateType%2CResultsFirstPostDate%2CPrimaryOutcomeMeasure%2CPrimaryOutcomeTimeFrame%2CSecondaryOutcomeMeasure%2CSecondaryOutcomeTimeFrame%2CMinimumAge%2CMaximumAge%2CSex%2CLocationCountry%2CStudyFirstPostDate&query.cond=Stroke'
registry=json.loads(get(query))
studies=registry['studies']
assert len(studies)==registry['totalCount'] and 'nextPageToken' not in registry, 'Split a result above 1,000 records before comparing.'
src=[('ClinicalTrials.gov structured records',query)]
seen=set()
discard=collections.Counter()
rows=[]
def match(pattern,text):
    return re.search(pattern,text,re.I) is not None
def join(values):
    return ' | '.join(dict.fromkeys(s.strip() for s in values if s.strip()))
def bad(test,reason):
    if test:discard[reason]+=1
    return test
def count(col,value='Yes'):
    return sum(r[col]==value for r in rows)
def finish(cols,method,scope,order,actions,headline,summary):
    summarise('Registry records',len(studies),discard,rows,cols+['Source URL'],src,method,scope,order,actions,headline,summary,'All searches used the US National Library of Medicine registry. Terms can miss synonyms. Each NCT identifier counts once. The query returns live records that may change after this extract.')
for study in studies:
    p=study['protocolSection']
    ids=p['identificationModule']
    n=ids['nctId']
    t=ids.get('briefTitle','').strip()
    st=p['statusModule']
    if bad(n in seen,'Duplicate identifier') or bad(not t or st.get('studyFirstPostDateStruct',{}).get('date','9999')>'2026-12-16','Missing title or not posted by 16 December 2026'):continue
    seen.add(n)
    link='https://clinicaltrials.gov/study/'+n
    c=join(p.get('conditionsModule',{}).get('conditions',[]))
    ivs=p.get('armsInterventionsModule',{}).get('interventions',[])
    iv=join(u['name'] for u in ivs)
    types=join(u['type'] for u in ivs)
    body=join([t,c,iv])
    sponsor=p['sponsorCollaboratorsModule']['leadSponsor']['name']
    des=p.get('designModule',{})
    size=des.get('enrollmentInfo',{})
    age=p.get('eligibilityModule',{})
    om=p.get('outcomesModule',{})
    first=om.get('primaryOutcomes',[])
    measures=first+om.get('secondaryOutcomes',[])
    ms=join(a.get('measure','') for a in measures)
    if bad(not match('stroke|hemipar|cerebrovascular',c),'No stroke or hemiparesis term in conditions'):continue
    if bad(des.get('studyType')!='INTERVENTIONAL','Not interventional'):continue
    if bad(not match(r'hand|wrist|upper limb|upper extremit|finger|forearm|arm function',body),'No explicit upper limb term'):continue
    if bad(not match(r'home.based|at home|in.home|telerehab|home training|home exercise',body),'No home or telerehabilitation wording'):continue
    if bad('DEVICE' not in types,'No registered device arm'):continue
    if bad(not ms,'No outcome names'):continue
    def outcomes(pattern):
        return join(x['measure'] for x in measures if match(pattern,x['measure']))
    use=outcomes(r'\badherence\b|\bcompliance\b|device usage|device use\b|sessions completed|completed sessions')
    move=outcomes(r'fugl[\W_]*meyer|\bfma\b|\barat\b|action research arm|box[\s-]*(and|&|n)?[\s-]*blocks?|\bbbt\b|wolf motor|\bwmft\b')
    home='Home' if match('home',body) else 'Remote wording only'
    rows.append([n,t,int(bool(use))+int(bool(move)),'Yes' if use else 'No','Yes' if move else 'No',home,use or 'No match',move or 'No match',iv,link])
rows.sort(key=lambda r:(-r[2],r[5]!='Home',r[3]!='Yes',r[0]))
both=count(2,2)
assert both>0
actions=[f"{rows[0][0]} combines a compliance questionnaire with Box and Block. Compare the questionnaire with a week of device logs.",
         f"{rows[1][0]} reports use per active day. Check whether days with no exercise disappear from the average.",
         f"{rows[2][0]} names both adherence and discontinuation. Keep a missed session separate from leaving the programme."]
finish(['Trial','Device study','Domains','Adherence or use','Motor test','Setting language','Matched use measures','Matched motor measures','Intervention names'],
'The search covered stroke and hemiparesis studies naming the upper limb and home exercise or telerehabilitation in the title, conditions or interventions. Each record had to list a device intervention. We searched primary and secondary outcome names for adherence, compliance, device use or usage and sessions completed. The motor tests were Fugl–Meyer, Action Research Arm Test, Box and Block, and Wolf Motor Function Test, including common abbreviations.',
'A named adherence measure may be self-reported, relate to the whole programme or reflect treatment discontinuation. Remote rehabilitation can take place in hospital. The setting column separates studies that mention home from those with remote wording alone. Actual device use and clinical benefit are unknown.',
'One point per named domain. Ties favour explicit home wording, then a use measure, then trial ID.',actions,
f'{both} of {len(rows)} remote stroke studies name both use and movement measures',
f'Across {len(rows)} upper limb device studies, {count(3)} name adherence or use and {count(4)} name a standard motor test. Of the {both} that name both, {sum(r[2]==2 and r[5]=="Home" for r in rows)} explicitly mention home in their title, condition or intervention. Compare the measurement schedules before deciding how often a home device should record exercises.')
