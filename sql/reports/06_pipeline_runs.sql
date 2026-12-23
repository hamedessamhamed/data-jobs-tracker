-- report: Last 10 pipeline runs
select
    run_id,
    run_at::timestamp(0) as run_at,
    source,
    raw_jobs,
    clean_jobs,
    skills_rows,
    status
from pipeline_runs
order by run_id desc
limit 10;
