#include "srrip.h"
#include <algorithm>

champsim::modules::replacement::register_module<p09_srrip> p09_srrip_register("p09_srrip");

long p09_srrip::find_victim(uint32_t, uint64_t, long set, const champsim::cache_block*, champsim::address, champsim::address, access_type) {
  for (;;) {
    for (long way = 0; way < state.ways; ++way)
      if (rrpv[state.index(set, way)] == 3) { state.record_victim(set, way); return way; }
    for (long way = 0; way < state.ways; ++way) ++rrpv[state.index(set, way)];
  }
}

void p09_srrip::update_replacement_state(uint32_t, long set, long way, champsim::address, champsim::address, champsim::address, access_type type, bool hit) {
  if (hit && p09::is_demand(type)) rrpv[state.index(set, way)] = 0;
  state.record_access(set, way, type, hit, true);
}

void p09_srrip::replacement_cache_fill(uint32_t, long set, long way, champsim::address, champsim::address, champsim::address, access_type type) {
  rrpv[state.index(set, way)] = 2;
  state.record_fill(set, way, type);
}
