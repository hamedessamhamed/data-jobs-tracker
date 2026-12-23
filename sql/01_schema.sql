-- Project tables. This file runs automatically every time load runs,
-- which is why every statement uses "if not exists".

create table if not exists jobs (
    job_key           text primary key,          -- source:external_id
    source            text        not null,
    external_id       text        not null,
    title             text        not null,
    title_norm        text        not null,      -- lowercased title for matching and reports
    company           text,
    company_norm      text,
    category          text,
    job_type          text,
    location          text,
    salary            text,
    publication_date  date,
    first_seen_date   date        not null,      -- first day the pipeline saw the job
    url               text,
    description_clean text,
    updated_at        timestamptz not null default now(),
    unique (source, external_id)
);

create index if not exists jobs_publication_date_idx on jobs (publication_date desc);
create index if not exists jobs_first_seen_idx        on jobs (first_seen_date desc);
create index if not exists jobs_company_idx           on jobs (company_norm);

-- One row per (job, skill). Source of the "most requested skills" report.
create table if not exists job_skills (
    job_key text not null references jobs (job_key) on delete cascade,
    skill   text not null,
    primary key (job_key, skill)
);

create index if not exists job_skills_skill_idx on job_skills (skill);

-- Run log: when the pipeline ran and how many rows it processed.
create table if not exists pipeline_runs (
    run_id      bigserial primary key,
    run_at      timestamptz not null default now(),
    source      text        not null,
    raw_jobs    int         not null default 0,
    clean_jobs  int         not null default 0,
    skills_rows int         not null default 0,
    status      text        not null default 'ok'
);
