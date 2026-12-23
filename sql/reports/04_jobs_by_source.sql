-- report: Jobs per source and how many list a salary
select
    source,
    count(*)                                        as jobs,
    count(*) filter (where coalesce(salary, '') <> '') as with_salary,
    min(publication_date)                           as oldest_posting,
    max(publication_date)                           as newest_posting
from jobs
group by source
order by jobs desc;
