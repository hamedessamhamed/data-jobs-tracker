-- report: Top 20 skills requested in data job postings
select
    s.skill,
    count(*)                                              as jobs,
    round(100.0 * count(*) / (select count(*) from jobs), 1) as pct_of_jobs
from job_skills s
group by s.skill
order by jobs desc, s.skill
limit 20;
