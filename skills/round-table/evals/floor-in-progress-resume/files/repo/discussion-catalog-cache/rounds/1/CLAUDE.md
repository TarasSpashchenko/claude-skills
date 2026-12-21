# CLAUDE, round 1
### OQ-1 Cache key granularity
Stance: answer. Cache per product and per listing page; a listing entry holds product IDs only and is rendered from product entries, so a price change touches one key (inferred from design.md, Proposal).
### OQ-2 Invalidation
Stance: answer. Event-driven invalidation from `pricing.changed` and `stock.changed`, plus a TTL as a safety net (read: design.md, Proposal names both topics).
### OQ-3 TTL values
Stance: answer. Product entries 45 s, listing entries 30 s, both inside PR-1's 60 s price lag (read: decisions.md, PR-1).
Close-out check (CLAUDE, round 1): ready to close no; still open: all three items.
