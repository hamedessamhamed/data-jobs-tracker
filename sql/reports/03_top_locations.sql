-- report: Top 10 locations in postings
select
    case
        when lower(trim(place)) in ('usa', 'us', 'us only', 'usa only', 'united states') then 'USA'
        when lower(trim(place)) in ('uk', 'uk only', 'united kingdom') then 'UK'
        else trim(place)
    end      as location,
    count(distinct job_key) as jobs
from jobs,
     regexp_split_to_table(coalesce(location, ''), ',') as place
where trim(place) <> ''
group by 1
order by jobs desc, location
limit 10;
