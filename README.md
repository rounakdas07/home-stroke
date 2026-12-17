# 7 of 20 remote stroke studies name both use and movement measures

Prepared for Bioliberty by Rounak Das, 16 December 2026

Across 20 upper limb device studies, 8 name adherence or use and 16 name a standard motor test. Of the 7 that name both, 3 explicitly mention home in their title, condition or intervention. Compare the measurement schedules before deciding how often a home device should record exercises.

## Data and checks

Pulled on 16 December 2026.

- [ClinicalTrials.gov structured records](https://clinicaltrials.gov/api/v2/studies?query.term=%28%22home%22+OR+%22telerehabilitation%22%29+AND+%28%22upper+limb%22+OR+%22upper+extremity%22+OR+%22hand%22%29&countTotal=true&pageSize=1000&fields=NCTId%2CBriefTitle%2CCondition%2CInterventionName%2CInterventionType%2CStudyType%2CPhase%2COverallStatus%2CLeadSponsorName%2CStartDate%2CEnrollmentCount%2CEnrollmentType%2CPrimaryCompletionDate%2CPrimaryCompletionDateType%2CResultsFirstPostDate%2CPrimaryOutcomeMeasure%2CPrimaryOutcomeTimeFrame%2CSecondaryOutcomeMeasure%2CSecondaryOutcomeTimeFrame%2CMinimumAge%2CMaximumAge%2CSex%2CLocationCountry%2CStudyFirstPostDate&query.cond=Stroke)

The search covered stroke and hemiparesis studies naming the upper limb and home exercise or telerehabilitation in the title, conditions or interventions. Each record had to list a device intervention. We searched primary and secondary outcome names for adherence, compliance, device use or usage and sessions completed. The motor tests were Fugl–Meyer, Action Research Arm Test, Box and Block, and Wolf Motor Function Test, including common abbreviations.

One point per named domain. Ties favour explicit home wording, then a use measure, then trial ID.

A named adherence measure may be self-reported, relate to the whole programme or reflect treatment discontinuation. Remote rehabilitation can take place in hospital. The setting column separates studies that mention home from those with remote wording alone. Actual device use and clinical benefit are unknown.

## Reproduce the analysis

Use Python 3.12 and curl. In a new virtual environment run the following commands in this directory.

```sh
python analyse.py
python render.py
```

The analysis downloads public data into a local .cache directory. Use a fresh directory to check for source revisions. It writes data.csv, analysis.json and quality-report.txt, including ten rows sampled with seed 161226. The second script builds index.html. Open it directly in a browser. Data are embedded in the page and search works locally.

The published text reflects the dated extract. Check the findings, order and suggested follow-up questions before using a later release. Original data rights remain with the respective publishers.
