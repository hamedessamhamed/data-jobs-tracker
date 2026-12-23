-- report: Top 15 skills in engineering roles (title contains engineer / developer / architect / scientist)
select
    s.skill,
    count(*) as jobs
from job_skills s
join jobs j on j.job_key = s.job_key
where j.title_norm ~ '(engineer|developer|architect|scientist)'
group by s.skill
order by jobs desc, s.skill
limit 15;
