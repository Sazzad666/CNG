-- Sample proof items. Safe to run repeatedly (never overwrites). Settings defaults live in src/settings/defaults.js.
INSERT INTO proof_items (client, label, amount, currency, time_label, is_sample, is_published, sort)
SELECT * FROM (
  SELECT 'Kantha House' c, 'New order #1043 · 2 × Katan silk' l, 2400 a, 'bdt' cu, '2:14 AM' t, 1 s, 1 p, 1 o
  UNION ALL SELECT 'Dhaka Dhoti', 'New order #218 · Panjabi set', 3200, 'bdt', '1:47 AM', 1, 1, 2
  UNION ALL SELECT 'Bela Bakes', 'New order #77 · Birthday cake 2 lb', 1800, 'bdt', '12:58 AM', 1, 1, 3
) seed WHERE NOT EXISTS (SELECT 1 FROM proof_items);
