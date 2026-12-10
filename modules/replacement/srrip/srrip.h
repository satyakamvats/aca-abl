#ifndef P09_SRRIP_H
#define P09_SRRIP_H
#include <vector>
#include "../p09_common/p09_common.h"

struct p09_srrip : public champsim::modules::replacement {
  p09::line_state state;
  std::vector<uint8_t> rrpv;
  explicit p09_srrip(champsim::modules::ModuleBuilder builder) : state(builder), rrpv(static_cast<std::size_t>(state.sets * state.ways), 3) {}
  void initialize_replacement() override {}
  long find_victim(uint32_t, uint64_t, long set, const champsim::cache_block*, champsim::address, champsim::address, access_type) override;
  void update_replacement_state(uint32_t, long set, long way, champsim::address, champsim::address, champsim::address, access_type type, bool hit) override;
  void replacement_cache_fill(uint32_t, long set, long way, champsim::address, champsim::address, champsim::address, access_type type) override;
  void replacement_final_stats() override { state.final_stats(); }
};
#endif
