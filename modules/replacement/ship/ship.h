#ifndef P09_SHIP_H
#define P09_SHIP_H
#include <array>
#include <vector>
#include "../p09_common/p09_common.h"

struct p09_ship : public champsim::modules::replacement {
  static constexpr std::size_t SHCT_ENTRIES = 1U << 14;
  static constexpr uint8_t SHCT_MAX = 7;
  p09::line_state state;
  std::vector<uint8_t> rrpv;
  std::vector<uint16_t> line_signature;
  std::vector<uint8_t> outcome;
  std::array<uint8_t, SHCT_ENTRIES> shct{};

  explicit p09_ship(champsim::modules::ModuleBuilder builder)
      : state(builder), rrpv(static_cast<std::size_t>(state.sets * state.ways), 3),
        line_signature(static_cast<std::size_t>(state.sets * state.ways), 0),
        outcome(static_cast<std::size_t>(state.sets * state.ways), 0) { shct.fill(0); }
  void initialize_replacement() override {}
  long find_victim(uint32_t, uint64_t, long set, const champsim::cache_block*, champsim::address, champsim::address, access_type) override;
  void update_replacement_state(uint32_t, long set, long way, champsim::address, champsim::address ip, champsim::address, access_type type, bool hit) override;
  void replacement_cache_fill(uint32_t, long set, long way, champsim::address, champsim::address ip, champsim::address, access_type type) override;
  void replacement_final_stats() override { state.final_stats(); }
};
#endif
