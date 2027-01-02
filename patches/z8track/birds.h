/* SPDX-License-Identifier: GPL-3.0-only
 * Which bird the camera follows (NikonFirmwarePatch).  Subject detection: Birds, AF areas without a
 * limit of the user's own (Auto-area AF).  Included by track.c after SubjectPolicy v2.
 *
 * Nikon keeps a lost animal for 0.5 s, and SubjectPolicy defends the subject it has.  Here only real
 * finds of the detector count: +0E0 is the time of a part's last find, +0D8 the detector's score.
 * (+050, which SubjectPolicy calls confidence, is the time in ms for which a part has been known.)
 * A look is one pass of the detector with at least one find.
 *
 * Roof ends and lamps can score as high as a bird, and they come and go, but they do not move.  So the
 * rule remembers the places of the other finds, relative to the subject.  A find at a known place is
 * scenery; finds at new places, each close to the one before, are the trail of a flying bird.
 * (Nikon's group numbers cannot tell: a flying bird gets a new group every few looks.)
 *
 *   no subject              Nikon's choice when it is seen now, else the best find
 *   subject still found     leave it only for clearly better finds on such a trail
 *   subject missed          leave it for finds on such a trail
 *
 * The rule only chooses between subjects.  It never takes the subject away: when nothing else
 * qualifies, Nikon's own time limit decides.  It compares find times with each other only; the field
 * "timestamp" of z8_commit_ctx_t holds the address of the time, not the time. */
#define BIRD_VA     (Z8_AI_HUB_STATE_VA + 0x300u)
#define BIRD_LEAD   40                /* a rival's score must be higher by more than this */
#define BIRD_SWITCH 160               /* sum of the leads at which the camera switches */
#define BIRD_TRAIL  2                 /* length of the trail before a switch */
#define BIRD_PLACES 12

typedef struct {
    uint64_t look;                    /* time of the newest find */
    uint64_t mine_at;                 /* last find of the subject */
    uint32_t on;                      /* setting is Birds */
    uint32_t gap, own;                /* usual time between looks, and between finds of the subject */
    int32_t  gid, credit;
    uint32_t trail;                   /* finds at new places in a row, each close to the one before */
    uint32_t next;
    int16_t  tx, ty;                  /* the last of them, from the subject */
    struct { int16_t dx, dy; } place[BIRD_PLACES];      /* where other things were, from the subject */
} bird_state_t;
_Static_assert(sizeof(bird_state_t) <= 0x60u, "the IPU submit gate starts at +360");

static bird_state_t *bird_state(void) { return (bird_state_t *)(uintptr_t)BIRD_VA; }

/* Time of the last find of a group, the best score of that look, and its part. */
static uint64_t bird_seen(const z8_subject_db_t *db, const z8_subject_group_t *g, int32_t *score,
                          const z8_subject_part_t **part) {
    static const uint8_t cats[] = { Z8_CAT_ANIMAL_ENTIRE, Z8_CAT_ANIMAL_HEAD, Z8_CAT_ANIMAL_LEYE, Z8_CAT_ANIMAL_REYE };
    uint64_t when = 0u;
    *score = 0;
    *part = 0;
    for (uint32_t i = 0u; i < sizeof(cats); ++i) {
        const z8_subject_part_t *p = pol_get_part(db, g, cats[i]);
        if (!p || p->det_timestamp == 0u) continue;
        if (p->det_timestamp < when) continue;
        if (p->det_timestamp > when) *score = 0;
        when = p->det_timestamp;
        if (p->det_conf > *score) *score = p->det_conf;
        if (!*part || (*part)->det_timestamp < when) *part = p;    /* whole bird before head */
    }
    return when;
}

static uint32_t bird_mean(uint32_t mean, uint64_t d) {
    return d < 500000u ? (mean * 3u + (uint32_t)d) / 4u : mean;
}

/* Is the find at a place, seen from the subject, where nothing has been found yet?  The subject's own
 * place is the one the camera uses now: its find, or the one of the picture tracker. */
static int bird_new_place(const bird_state_t *b, const z8_subject_part_t *r, const z8_rect16_t *at) {
    int32_t size = r->det_w > r->det_h ? r->det_w : r->det_h, near = 3 + size / 8;

    for (uint32_t i = 0u; i < BIRD_PLACES; ++i) {
        int32_t x = r->det_cx - at->x - b->place[i].dx, y = r->det_cy - at->y - b->place[i].dy;
        if (x <= near && -x <= near && y <= near && -y <= near) return 0;
    }
    return 1;
}

/* Returns the candidate to follow, or -1 when there is none at all. */
static int32_t bird_choose(z8_subject_policy_state_t *st, const z8_commit_ctx_t *ctx,
                           const pol_cand_t *cands, int32_t n, int32_t stock) {
    bird_state_t *b = bird_state();
    const z8_subject_db_t *db = ctx->db;
    const z8_subject_part_t *part, *mine_part = 0;
    uint64_t newest = 0u, mine_at = 0u, stock_at = 0u;
    int32_t score, mine = -1, mine_score = 0, best = -1, best_score = 0;
    uint32_t is_new = 0u;
    z8_rect16_t at;

    if (!db) return stock;
    for (int32_t k = 0; k < n; ++k) {
        if (cands[k].all_expired != 0u || !cands[k].grp) continue;
        uint64_t t = bird_seen(db, cands[k].grp, &score, &part);
        if (t > newest) newest = t;
        if (k == stock) stock_at = t;
        if (cands[k].gid == st->active_gid) { mine = k; mine_at = t; mine_score = score; mine_part = part; }
    }
    int look = newest > b->look;
    if (look && b->look != 0u) b->gap = bird_mean(b->gap, newest - b->look);
    if (newest != 0u) b->look = newest;
    if (b->gid != st->active_gid) {
        b->gid = st->active_gid;
        b->credit = 0;
        b->trail = 0u;
        b->own = b->gap;
        b->mine_at = 0u;
        for (uint32_t i = 0u; i < BIRD_PLACES; ++i) b->place[i].dx = 0x7fff;
    }
    if (mine >= 0 && (!look || !mine_part || !pol_part_get_rect_safe(mine_part, &at))) return mine;
    if (mine < 0 && stock_at != 0u && stock_at == newest) return stock;

    for (int32_t k = 0; k < n && k < 32; ++k) {
        if (k == mine || newest == 0u || cands[k].all_expired != 0u || !cands[k].grp) continue;
        if (bird_seen(db, cands[k].grp, &score, &part) != newest) continue;
        if (mine >= 0) {
            if (!bird_new_place(b, part, &at)) continue;
            is_new |= 1u << k;
        }
        if (score > best_score) { best_score = score; best = k; }
    }
    if (mine < 0) return best >= 0 ? best : stock;
    for (int32_t k = 0; k < n && k < 32; ++k) {
        if ((is_new >> k & 1u) == 0u) continue;
        (void)bird_seen(db, cands[k].grp, &score, &part);
        b->place[b->next % BIRD_PLACES].dx = (int16_t)(part->det_cx - at.x);
        b->place[b->next++ % BIRD_PLACES].dy = (int16_t)(part->det_cy - at.y);
    }
    if (mine_at > b->mine_at) {
        if (b->mine_at != 0u) b->own = bird_mean(b->own, mine_at - b->mine_at);
        b->mine_at = mine_at;
    }

    int missed = mine_at != newest;
    if (best < 0) b->credit -= BIRD_LEAD / 4;
    else {
        (void)bird_seen(db, cands[best].grp, &score, &part);
        int32_t x = part->det_cx - at.x, y = part->det_cy - at.y, dx = x - b->tx, dy = y - b->ty;
        int32_t far = 12 + (part->det_w > part->det_h ? part->det_w : part->det_h);
        if (b->trail != 0u && dx <= far && -dx <= far && dy <= far && -dy <= far) b->trail++;
        else { b->trail = 1u; b->credit = 0; }
        b->tx = (int16_t)x;
        b->ty = (int16_t)y;
        if (!missed) b->credit += best_score - mine_score - BIRD_LEAD;
        /* Missed for longer than usual for this subject; longer still when the find is weaker. */
        else if ((newest - mine_at) * 2u > (uint64_t)b->own * (best_score + 50 >= mine_score ? 5u : 9u))
            b->credit = BIRD_SWITCH;
    }
    if (b->credit <= 0) { b->credit = 0; if (!missed) b->trail = 0u; }
    return best >= 0 && b->credit >= BIRD_SWITCH && b->trail >= BIRD_TRAIL ? best : mine;
}
