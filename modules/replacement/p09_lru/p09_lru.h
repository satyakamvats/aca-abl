#ifndef P09_LRU_H
#define P09_LRU_H
#include "../p09_common/p09_common.h"

struct p09_lru : public champsim::modules::replacement {
  p09::line_state state;
  explicit p09_lru(CACHE* cache) : replacement(cache), state(cache) {}
  void initialize_replacement() {}
  long find_victim(uint32_t, uint64_t, long set, const champsim::cache_block *, champsim::address, champsim::address, access_type)
  {
    long victim = state.lru_victim(set);
    state.record_victim(set, victim);
    return victim;
  }
  void update_replacement_state(uint32_t, long set, long way, champsim::address, champsim::address, champsim::address, access_type type, bool hit) { state.record_access(set, way, type, hit, true); }
  void replacement_cache_fill(uint32_t, long set, long way, champsim::address, champsim::address, champsim::address, access_type type) { state.record_fill(set, way, type); }
  void replacement_final_stats() { state.final_stats(); }
};
#endif
