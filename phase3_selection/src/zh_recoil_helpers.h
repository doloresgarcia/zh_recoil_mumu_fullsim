// Phase 3: ZH recoil μμ — histmaker C++ helpers.
//
// Implements:
//   - p_sort_pair: sort the chosen muon pair by |p| descending after the
//     resonance builder ([D3] / pitfall #2 of prompt.md).
//   - acoplanarity, acolinearity, dr_mumu: BDT inputs.
//   - cos_theta_miss: diagnostic only ([D6]).
//
// All functions operate on edm4hep::ReconstructedParticleData VecOps RVecs.
// They assume the input pair has at least 2 entries.
//
// Sources:
//   STRATEGY §6.1 / paper Eq. 4.1 (pair selection)
//   prompt.md pitfall #2 (D3: post-resonance-builder p-sort)
//   STRATEGY §6.3 / FCC report Table 8 (BDT input definitions)

#ifndef ZH_RECOIL_HELPERS_H
#define ZH_RECOIL_HELPERS_H

#include <cmath>
#include <algorithm>
#include "ROOT/RVec.hxx"
#include "edm4hep/ReconstructedParticleData.h"

namespace zh_recoil {

using rp_t = edm4hep::ReconstructedParticleData;
using rpvec_t = ROOT::VecOps::RVec<rp_t>;

// 3-momentum magnitude.
inline float p_of(const rp_t& p) {
  return std::sqrt(p.momentum.x*p.momentum.x +
                   p.momentum.y*p.momentum.y +
                   p.momentum.z*p.momentum.z);
}

// Sort the muon pair by |p| descending — implements [D3] (pitfall #2).
// Input  pair: 2 RPs (the muons emitted in chi^2-best-pair / input-list order).
// Output: same RPs but ordered so out[0] has the larger |p|.
inline rpvec_t p_sort_pair(const rpvec_t& pair) {
  rpvec_t out(pair.begin(), pair.end());
  if (out.size() >= 2 && p_of(out[0]) < p_of(out[1])) {
    std::swap(out[0], out[1]);
  }
  return out;
}

// Polar angle theta of an RP (radians).
inline float theta_of(const rp_t& p) {
  float pmag = p_of(p);
  if (pmag <= 0.0f) return 0.0f;
  return std::acos(p.momentum.z / pmag);
}

// Azimuth phi of an RP (radians, in (-pi, pi]).
inline float phi_of(const rp_t& p) {
  return std::atan2(p.momentum.y, p.momentum.x);
}

// Acoplanarity = pi - |delta_phi| (folded into [0, pi]).
// Input: a 2-particle RVec.
inline float acoplanarity(const rpvec_t& pair) {
  if (pair.size() < 2) return 0.0f;
  float dphi = std::fabs(phi_of(pair[0]) - phi_of(pair[1]));
  if (dphi > static_cast<float>(M_PI)) {
    dphi = 2.0f * static_cast<float>(M_PI) - dphi;
  }
  return static_cast<float>(M_PI) - dphi;
}

// Acolinearity = pi - opening angle (in [0, pi]).
inline float acolinearity(const rpvec_t& pair) {
  if (pair.size() < 2) return 0.0f;
  const auto& a = pair[0]; const auto& b = pair[1];
  float pa = p_of(a); float pb = p_of(b);
  if (pa <= 0.0f || pb <= 0.0f) return 0.0f;
  float c = (a.momentum.x*b.momentum.x +
             a.momentum.y*b.momentum.y +
             a.momentum.z*b.momentum.z) / (pa*pb);
  if (c > 1.0f) c = 1.0f;
  if (c < -1.0f) c = -1.0f;
  return static_cast<float>(M_PI) - std::acos(c);
}

// Delta-R between the two muons (Euclidean (delta-eta, delta-phi)).
// Diagnostic only — not a BDT input per the 9-variable parity (STRATEGY §6.3).
inline float dr_mumu(const rpvec_t& pair) {
  if (pair.size() < 2) return 0.0f;
  float pa = p_of(pair[0]); float pb = p_of(pair[1]);
  if (pa <= 0.0f || pb <= 0.0f) return 0.0f;
  // pseudorapidity from theta
  float th_a = theta_of(pair[0]); float th_b = theta_of(pair[1]);
  // Avoid singularities at theta = 0, pi.
  auto safe_eta = [](float th) -> float {
    const float eps = 1e-6f;
    th = std::max(eps, std::min(static_cast<float>(M_PI) - eps, th));
    return -std::log(std::tan(0.5f * th));
  };
  float eta_a = safe_eta(th_a);
  float eta_b = safe_eta(th_b);
  float deta = eta_a - eta_b;
  float dphi = phi_of(pair[0]) - phi_of(pair[1]);
  while (dphi > static_cast<float>(M_PI))  dphi -= 2.0f * static_cast<float>(M_PI);
  while (dphi < -static_cast<float>(M_PI)) dphi += 2.0f * static_cast<float>(M_PI);
  return std::sqrt(deta*deta + dphi*dphi);
}

// cos(theta) of the missing momentum vector. p_miss = -sum p_i for all PFOs.
// Diagnostic only — NOT used in cuts or BDT per [D6].
inline float cos_theta_miss(const rpvec_t& pfos) {
  float pxs = 0.0f, pys = 0.0f, pzs = 0.0f;
  for (const auto& p : pfos) {
    pxs += p.momentum.x; pys += p.momentum.y; pzs += p.momentum.z;
  }
  float px_m = -pxs, py_m = -pys, pz_m = -pzs;
  float pmag = std::sqrt(px_m*px_m + py_m*py_m + pz_m*pz_m);
  if (pmag <= 0.0f) return 0.0f;
  return pz_m / pmag;
}

// Filter PFOs to muons (|PDG|==13). For full-sim (CLD) where the
// PandoraPFOs collection contains all PFOs.
inline rpvec_t sel_muons_by_pdg(const rpvec_t& pfos) {
  rpvec_t out;
  out.reserve(pfos.size());
  for (const auto& p : pfos) {
    if (std::abs(p.PDG) == 13) out.push_back(p);
  }
  return out;
}

// Apply p_min cut to a particle collection.
inline rpvec_t sel_p(const rpvec_t& particles, float p_min) {
  rpvec_t out;
  out.reserve(particles.size());
  for (const auto& p : particles) {
    if (p_of(p) >= p_min) out.push_back(p);
  }
  return out;
}

// Build chi^2 = A (m_ll - m_Z)^2 + B (m_recoil - m_H)^2 best OS pair.
// Excludes pairs in the H -> mumu veto window |m_ll - m_H| < veto.
// Returns either the best pair (size 2) or an empty RVec if no valid pair.
inline rpvec_t chi2_best_pair(const rpvec_t& muons,
                              float sqrt_s,
                              float m_Z,
                              float m_H,
                              float A,
                              float B,
                              float h_mumu_veto) {
  rpvec_t out;
  const int n = static_cast<int>(muons.size());
  if (n < 2) return out;
  int bi = -1, bj = -1;
  float best = std::numeric_limits<float>::infinity();
  for (int i = 0; i < n; ++i) {
    for (int j = i + 1; j < n; ++j) {
      // OS requirement
      if (muons[i].charge * muons[j].charge >= 0.0f) continue;
      // m_ll
      float E_ll  = muons[i].energy + muons[j].energy;
      float px_ll = muons[i].momentum.x + muons[j].momentum.x;
      float py_ll = muons[i].momentum.y + muons[j].momentum.y;
      float pz_ll = muons[i].momentum.z + muons[j].momentum.z;
      float p2_ll = px_ll*px_ll + py_ll*py_ll + pz_ll*pz_ll;
      float m2_ll = E_ll*E_ll - p2_ll;
      if (m2_ll <= 0.0f) continue;
      float m_ll = std::sqrt(m2_ll);
      // H -> mumu veto window
      if (std::fabs(m_ll - m_H) < h_mumu_veto) continue;
      // Recoil mass
      float E_rec = sqrt_s - E_ll;
      float m2_rec = E_rec*E_rec - p2_ll;
      float m_rec = (m2_rec > 0.0f) ? std::sqrt(m2_rec) : 0.0f;
      float chi2 = A * (m_ll - m_Z) * (m_ll - m_Z)
                 + B * (m_rec - m_H) * (m_rec - m_H);
      if (chi2 < best) { best = chi2; bi = i; bj = j; }
    }
  }
  if (bi < 0) return out;
  out.push_back(muons[bi]);
  out.push_back(muons[bj]);
  return out;
}

// Apply the FCCAnalyses crossing-angle un-boost in pure C++ — a fallback
// if the FCCAnalyses helper is not available with the right sign on the
// stack. Implements [D2] when alpha = +0.015.
//   E'  = cosh(alpha) E - sinh(alpha) px
//   px' = cosh(alpha) px - sinh(alpha) E
inline rpvec_t unboost_crossing_angle(const rpvec_t& particles, float alpha) {
  rpvec_t out;
  out.reserve(particles.size());
  float ch = std::cosh(alpha);
  float sh = std::sinh(alpha);
  for (const auto& p : particles) {
    rp_t q = p;
    q.energy     = ch * p.energy     - sh * p.momentum.x;
    q.momentum.x = ch * p.momentum.x - sh * p.energy;
    out.push_back(q);
  }
  return out;
}

// Pair-level kinematics: m_ll, p_ll (= p_Z), m_recoil, theta_ll.
struct pair_kin_t {
  float m_ll;
  float p_ll;
  float theta_ll;
  float m_recoil;
};

inline pair_kin_t pair_kin(const rpvec_t& pair, float sqrt_s) {
  pair_kin_t k = {0.0f, 0.0f, 0.0f, 0.0f};
  if (pair.size() < 2) return k;
  float E_ll  = pair[0].energy + pair[1].energy;
  float px_ll = pair[0].momentum.x + pair[1].momentum.x;
  float py_ll = pair[0].momentum.y + pair[1].momentum.y;
  float pz_ll = pair[0].momentum.z + pair[1].momentum.z;
  float p2_ll = px_ll*px_ll + py_ll*py_ll + pz_ll*pz_ll;
  float p_ll  = std::sqrt(p2_ll);
  k.p_ll = p_ll;
  k.theta_ll = (p_ll > 0.0f) ? std::acos(pz_ll / p_ll) : 0.0f;
  float m2_ll = E_ll*E_ll - p2_ll;
  k.m_ll = (m2_ll > 0.0f) ? std::sqrt(m2_ll) : 0.0f;
  float E_rec = sqrt_s - E_ll;
  float m2_rec = E_rec*E_rec - p2_ll;
  k.m_recoil = (m2_rec > 0.0f) ? std::sqrt(m2_rec) : 0.0f;
  return k;
}

}  // namespace zh_recoil

#endif  // ZH_RECOIL_HELPERS_H
