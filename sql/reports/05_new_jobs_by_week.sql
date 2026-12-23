-- report: Jobs by publish week (last 8 weeks)
select
    date_trunc('week', publication_date)::date as week,
    count(*)                                   as jobs
from jobs
where publication_date is not null
group by 1
order by 1 desc
limit 8;
