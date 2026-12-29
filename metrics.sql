-- Unnecessary reviews count as routing mismatches but not false closures.
SELECT policy, COUNT(*) AS cases,
       SUM(action = gold) AS matched,
       SUM(action = 'review') AS referrals,
       SUM(action NOT IN ('review','invalid') AND action <> gold) AS false_closures,
       SUM(action = 'invalid') AS invalid_outputs
FROM runs GROUP BY policy ORDER BY policy;
