#ifndef P09_COMMON_H
#define P09_COMMON_H

#include <algorithm>
#include <cstdint>
#include <iostream>
#include <limits>
#include <vector>

#include "cache.h"
#include "modules.h"

namespace p09 {

// The DPC4 fork's class-based interface uses access_type rather than a raw
// integer. Writebacks are deliberately not treated as demand accesses.
inline bool is_prefetch(access_type type) { return type == access_type::PREFETCH; }
inline bool is_writeback(access_type type) { return type == access_type::WRITE; }
inline bool is_demand(access_type type) { return !is_prefetch(type) && !is_writeback(type); }

// Metadata is indexed by [set * ways + way]. The simulator stores byte-sized
// entries for convenient indexing, but the storage report counts the logical
// hardware bits separately. prefetched is the required one-bit per-line tag;
// demand_seen is an instrumentation bit used to define useless evictions.
struct line_state {
  long sets;
  long ways;
  std::vector<uint64_t> recency;
  std::vector<uint8_t> prefetched;
  std::vector<uint8_t> demand_seen;
  uint64_t tick = 1;
  uint64_t prefetch_fills = 0;
  uint64_t useless_prefetch_evictions = 0;

  explicit line_state(champsim::modules::ModuleBuilder builder)
      : sets(static_cast<long>(builder.get_parent<champsim::modules::cache_module>()->num_sets())),
        ways(static_cast<long>(builder.get_parent<champsim::modules::cache_module>()->num_ways())),
        recency(static_cast<std::size_t>(sets * ways), 0),
        prefetched(static_cast<std::size_t>(sets * ways), 0),
        demand_seen(static_cast<std::size_t>(sets * ways), 0) {}

  std::size_t index(long set, long way) const {
    return static_cast<std::size_t>(set * ways + way);
  }

  void record_fill(long set, long way, access_type type) {
    auto i = index(set, way);
    prefetched[i] = is_prefetch(type) ? 1 : 0;
    demand_seen[i] = 0;
    recency[i] = tick++;
    if (prefetched[i]) ++prefetch_fills;
  }

  void record_access(long set, long way, access_type type, bool hit, bool promote) {
    auto i = index(set, way);
    if (hit && is_demand(type)) {
      if (prefetched[i] && !demand_seen[i]) demand_seen[i] = 1;
    }
    if (hit && promote && !is_writeback(type)) recency[i] = tick++;
  }

  void record_victim(long set, long way) {
    auto i = index(set, way);
    if (prefetched[i] && !demand_seen[i]) ++useless_prefetch_evictions;
  }

  long lru_victim(long set) const {
    auto begin = recency.begin() + set * ways;
    auto end = begin + ways;
    return static_cast<long>(std::distance(begin, std::min_element(begin, end)));
  }

  void final_stats() const {
    std::cout << "P09_PREFETCH_FILL_COUNT " << prefetch_fills << '\n';
    std::cout << "P09_USELESS_PREFETCH_EVICTIONS " << useless_prefetch_evictions << '\n';
  }
};

inline uint32_t signature(champsim::address ip) {
  auto x = static_cast<uint64_t>(ip);
  x ^= x >> 17;
  x *= 0xed5ad4bbU;
  x ^= x >> 11;
  return static_cast<uint32_t>(x & 0x3fffU); // 14-bit SHiP-PC signature
}

inline bool sampled_set(long set) {
  return (set >= 0) && ((static_cast<uint64_t>(set) & 31U) == 0U); // 1/32 sets
}

} // namespace p09

#endif
