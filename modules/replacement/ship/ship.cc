#include "ship.h"

champsim::modules::replacement::register_module<p09_ship> p09_ship_register("p09_ship");

long p09_ship::find_victim(uint32_t, uint64_t, long set, const champsim::cache_block*, champsim::address, champsim::address, access_type type) {
  for (;;) {
    for (long way = 0; way < state.ways; ++way) {
      auto i = state.index(set, way);
      if (rrpv[i] == 3) {
        if (p09::sampled_set(set) && !p09::is_writeback(type)) {
          auto &counter = shct[line_signature[i]];
          if (outcome[i]) { if (counter < SHCT_MAX) ++counter; }
          else if (counter > 0) --counter;
        }
        state.record_victim(set, way);
        return way;
      }
    }
    for (long way = 0; way < state.ways; ++way) ++rrpv[state.index(set, way)];
  }
}

void p09_ship::update_replacement_state(uint32_t, long set, long way, champsim::address, champsim::address, champsim::address, access_type type, bool hit) {
  auto i = state.index(set, way);
  if (hit && p09::is_demand(type)) {
    outcome[i] = 1;
    rrpv[i] = 0;
  }
  state.record_access(set, way, type, hit, true);
}

void p09_ship::replacement_cache_fill(uint32_t, long set, long way, champsim::address, champsim::address ip, champsim::address, access_type type) {
  auto i = state.index(set, way);
  line_signature[i] = static_cast<uint16_t>(p09::signature(ip));
  outcome[i] = 0;
  auto prediction = shct[line_signature[i]] >= 4;
  // Set-sampled SHiP-PC: trained only on every 32nd set; unsampled sets use
  // the same prediction but do not update the SHCT on eviction.
  rrpv[i] = prediction ? 0 : 2;
  if (p09::is_prefetch(type)) rrpv[i] = 3;
  state.record_fill(set, way, type);
}
