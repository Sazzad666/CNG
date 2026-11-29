-- Default settings and sample proof items. Safe to run repeatedly (never overwrites).
INSERT IGNORE INTO settings (k, v) VALUES
  ('seats_total', '6'),
  ('seats_taken', '4'),
  ('whatsapp_number', '""'),
  ('banner_text', '""'),
  ('prices', '{"bdt":{"web":25000,"shop":45000,"ads":10000,"seo":12000,"brand":8000,"care":3000,"singara":18000,"biryani":35000,"kacchi":65000},"gbp":{"web":200,"shop":360,"ads":80,"seo":95,"brand":65,"care":25,"singara":145,"biryani":280,"kacchi":520},"aed":{"web":900,"shop":1620,"ads":360,"seo":430,"brand":290,"care":110,"singara":650,"biryani":1260,"kacchi":2340},"usd":{"web":250,"shop":450,"ads":100,"seo":120,"brand":80,"care":30,"singara":180,"biryani":350,"kacchi":650}}');

INSERT INTO proof_items (client, label, amount, currency, time_label, is_sample, is_published, sort)
SELECT * FROM (
  SELECT 'Kantha House' c, 'New order #1043 · 2 × Katan silk' l, 2400 a, 'bdt' cu, '2:14 AM' t, 1 s, 1 p, 1 o
  UNION ALL SELECT 'Dhaka Dhoti', 'New order #218 · Panjabi set', 3200, 'bdt', '1:47 AM', 1, 1, 2
  UNION ALL SELECT 'Bela Bakes', 'New order #77 · Birthday cake 2 lb', 1800, 'bdt', '12:58 AM', 1, 1, 3
) seed WHERE NOT EXISTS (SELECT 1 FROM proof_items);
