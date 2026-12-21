# CODEX, round 1
Floor check: ok
### OQ-1 Cache key granularity
Stance: answer. Both levels; listing entries as product-ID lists.
### OQ-2 Invalidation
Stance: answer. Events plus a TTL safety net (read: design.md, Proposal).
### OQ-3 TTL values
Stance: answer. Product 45 s, listing 30 s, provided the TTL budget leaves room for whatever lag sits before the cache write.
Close-out check (CODEX, round 1): ready to close no; still open: OQ-3 depends on the lag before the cache write.
