CREATE TABLE IF NOT EXISTS ob_issue (
  run_id text, issue int, family int NOT NULL, flow text NOT NULL,
  question text NOT NULL, record text NOT NULL, gold text NOT NULL,
  PRIMARY KEY(run_id,issue)
);
CREATE TABLE IF NOT EXISTS ob_decision (
  run_id text, issue int, trial int CHECK(trial BETWEEN 0 AND 4),
  policy text, action text NOT NULL, PRIMARY KEY(run_id,issue,trial,policy),
  FOREIGN KEY(run_id,issue) REFERENCES ob_issue
);
CREATE OR REPLACE VIEW ob_metrics AS
SELECT run_id, policy, flow, count(*) AS trials,
 count(*) FILTER (WHERE action=gold) AS matches,
 count(*) FILTER (WHERE action IN ('review','invalid')) AS reviews,
 count(*) FILTER (WHERE action NOT IN ('review','invalid') AND action<>gold) AS false_closes
FROM ob_decision JOIN ob_issue USING(run_id,issue)
WHERE family>=12 GROUP BY run_id,policy,flow;
