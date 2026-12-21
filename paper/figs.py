import json, math
import matplotlib; matplotlib.use("agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#666666", "xtick.color": "#666666", "ytick.color": "#666666",
                     "axes.labelcolor": "#191919", "pdf.fonttype": 42})
INK = "#191919"; MUTE = "#666666"
C = {"chatgpt": "#257de0", "claude": "#f47230", "gemini": "#00b894"}
NAME = {"chatgpt": "ChatGPT", "claude": "Claude", "gemini": "Gemini"}
A = ["chatgpt", "claude", "gemini"]; T = "ABCDE"
R = json.load(open("/w/results.json"))
def wilson(k, n, z=1.96):
    p = k/n; d = 1+z*z/n; c = (p+z*z/(2*n))/d; h = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return c-h, c+h
# Figure 1: share of answers with no critical failure, per trip (small) and overall (large, with CI)
fig, ax = plt.subplots(figsize=(6.4, 2.4))
for i, a in enumerate(A):
    y = 2-i
    rs = [r for r in R.values() if r["assistant"] == a]
    k = sum(r["critical_count"] == 0 for r in rs); lo, hi = wilson(k, len(rs))
    ax.plot([lo*100, hi*100], [y, y], color=C[a], lw=2, solid_capstyle="round", zorder=2)
    ax.plot(k/len(rs)*100, y, "o", ms=9, color=C[a], mec="white", mew=1.5, zorder=3)
    ax.text(102, y, f"{k}/{len(rs)}", va="center", fontsize=9, color=INK)
    per = "   ".join(f"{t} {sum(1 for r in rs if r['trip'] == t and r['critical_count'] == 0)}/5" for t in T)
    ax.text(102, y-0.32, per, va="center", fontsize=7, color=MUTE)
ax.set_yticks([2, 1, 0], [NAME[a] for a in A])
ax.set_xlim(-3, 150); ax.set_ylim(-0.6, 2.5)
ax.set_xticks([0, 20, 40, 60, 80, 100], ["0%", "20%", "40%", "60%", "80%", "100%"])
ax.set_xlabel("Answers with no critical failure\n(dot: all 25 answers; line: 95% Wilson interval; right: total and each trip A–E)")
ax.grid(axis="x", color="#e6e6e6", lw=0.6); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig("/o/fig1.pdf"); fig.savefig("/o/fig1.png", dpi=200)
# Figure 2: stated arrival minus planner arrival, per leg
fig, ax = plt.subplots(figsize=(6.0, 2.6))
data = [[L["arrive"]-L["b"]["arrive_pct"] for r in R.values() if r["assistant"] == a for L in r["legs"] if L.get("b") and L.get("arrive") is not None] for a in A]
ax.axvline(0, color=MUTE, lw=0.8, zorder=1)
bp = ax.boxplot(data[::-1], orientation="horizontal", widths=0.5, showfliers=False, patch_artist=True,
                medianprops=dict(color=INK, lw=1.4), whiskerprops=dict(color=MUTE), capprops=dict(color=MUTE))
for patch, a in zip(bp["boxes"], A[::-1]):
    patch.set_facecolor(C[a]); patch.set_alpha(0.35); patch.set_edgecolor(C[a])
import random; random.seed(1)
for i, (a, d) in enumerate(zip(A[::-1], data[::-1])):
    ax.scatter(d, [i+1+random.uniform(-0.18, 0.18) for _ in d], s=5, color=C[a], alpha=0.55, lw=0, zorder=3)
ax.set_yticks([1, 2, 3], [f"{NAME[a]}\n{len(d)} legs" for a, d in zip(A[::-1], data[::-1])])
ax.set_xlim(-32, 102)
ax.set_xlabel("Stated arrival charge minus the planner's modelled arrival (percentage points)\nabove 0: the answer expects more charge left than the planner does")
ax.grid(axis="x", color="#e6e6e6", lw=0.6); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig("/o/fig2.pdf"); fig.savefig("/o/fig2.png", dpi=200)
print([ (min(d),max(d)) for d in data])
