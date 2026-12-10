#ifndef P09_LRU_H
#define P09_LRU_H
#include "../p09_common/p09_common.h"

struct p09_lru : public champsim::modules::replacement {
  p09::line_state state;
  explicit p09_lru(champsim::modules::ModuleBuilder builder) : state(builder) {}
  void initialize_replacement() override {}
  long find_victim(uint32_t, uint64_t, long set, const champsim::cache_block*, champsim::address, champsim::address, access_type) override { return state.lru_victim(set); }
  void update_replacement_state(uint32_t, long set, long way, champsim::address, champsim::address, champsim::address, access_type type, bool hit) override { state.record_access(set, way, type, hit, true); }
  void replacement_cache_fill(uint32_t, long set, long way, champsim::address, champsim::address, champsim::address, access_type type) override { state.record_fill(set, way, type); }
  void replacement_final_stats() override { state.final_stats(); }
};
#endif
