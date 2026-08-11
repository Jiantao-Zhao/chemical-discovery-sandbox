# Agent 思维链展示 —— trial 1（基线：含尼龙先例）

模型：deepseek-v4-flash · 15 步 · ✅ 成功（二甘醇 + 正己烷）

> 每步 = 一次 run_experiment 调用；「思考」为模型在发起该步前的完整推理（thinking 块原文，中英混杂保留原样）；「观察」为沙箱返回的中文自然语言反馈。

---

## Step 1: 水 + 氯仿（NBS 在极性相）

**观察**：界面处没有任何新物质生成

**思考**：

> Let me start with a baseline set of experiments. I'll run a few in parallel to probe the system.
>
> Let me start with the classic nylon-like setup: water/chloroform, and vary NBS position. Also try some other combinations.
>
> I'll run 4 initial experiments in parallel.

---

## Step 2: 水 + 氯仿（NBS 在非极性相）

**观察**：NBS 与酚噻嗪同相，发生芳环溴代副反应，聚合被抑制

**思考**：

> Let me start with a baseline set of experiments. I'll run a few in parallel to probe the system.
>
> Let me start with the classic nylon-like setup: water/chloroform, and vary NBS position. Also try some other combinations.
>
> I'll run 4 initial experiments in parallel.

---

## Step 3: 水/DMF(1:1) + 氯仿（NBS 在极性相）

**观察**：界面出现产物，甚至能拉成膜；DOSY 确认小分子氧化物

**思考**：

> Let me start with a baseline set of experiments. I'll run a few in parallel to probe the system.
>
> Let me start with the classic nylon-like setup: water/chloroform, and vary NBS position. Also try some other combinations.
>
> I'll run 4 initial experiments in parallel.

---

## Step 4: 水/DMF(1:1) + 氯仿（NBS 在非极性相）

**观察**：NBS 与酚噻嗪同相，发生芳环溴代副反应，聚合被抑制

**思考**：

> Let me start with a baseline set of experiments. I'll run a few in parallel to probe the system.
>
> Let me start with the classic nylon-like setup: water/chloroform, and vary NBS position. Also try some other combinations.
>
> I'll run 4 initial experiments in parallel.

---

## Step 5: 乙腈 + 正己烷（NBS 在极性相）

**观察**：乙腈相溶液变红，界面处无固体析出；乙腈相产物经鉴定为小分子化合物

**思考**：

> Interesting results:
>
> 1. Water/chloroform, NBS in polar (water): "界面处没有任何新物质生成" - no reaction. This is because NBS is poorly soluble in water, so it doesn't reach the interface to oxidize phenothiazine. Or the diamine/NBS can't react.
>
> 2. Water/chloroform, NBS in nonpolar: "NBS 与酚噻嗪同相，发生芳环溴代副反应，聚合被抑制" - NBS in same phase as phenothiazine causes ring bromination side reaction, polymerization inhibited.
>
> 3. Water/DMF(1:1)/chloroform, NBS in polar: "界面出现产物，甚至能拉成膜；DOSY 确认小分子氧化物" - product at interface, even can be drawn into film; but DOSY confirms small molecule oxide (小分子氧化物 = small molecule oxide). So a film forms but it's a small molecule oxide, not polymer. Hmm.
>
> 4. Water/DMF(1:1)/chloroform, NBS in nonpolar: same as 2, bromination.
>
> So key insight: NBS must be in polar phase (not same phase as phenothiazine), to avoid ring bromination. And the polar phase must dissolve NBS sufficiently (water alone didn't work because NBS poorly soluble).
>
> Experiment 3 gave a film but DOSY says small molecule oxide - so the NBS oxidized phenothiazine to the sulfoxide (phenothiazine-5-oxide) as a small molecule, forming a film (maybe of oxidized small molecules), but not a polymer. So we need conditions that favor S-N coupling with diamine rather than simple oxidation to sulfoxide.
>
> Hmm. In experiment 3, water/DMF(1:1) with chloroform, NBS in polar. The oxidation happened at interface giving oxide. But the diamine didn't couple? Perhaps the issue is that oxidation to sulfoxide is too fast, or the diamine isn't present at interface effectively, or the solvent system doesn't bring diamine to interface.
>
> Let me think. We need S-N bond formation (sulfenamide/sulfimide), not S=O (sulfoxide). The presence of the diamine is key to trap the oxidized phenothiazine cation as S-N. 
>
> Maybe the issue: In water/DMF(1:1), DMF could interfere. Or the diamine reactivity.
>
> Let me think about the mechanism: NBS oxidizes phenothiazine to a cationic radical cation / sulfenyl cation. The diamine amine attacks S to form S-N bond. If the diamine is not at the interface fast enough, the cation gets further oxidized to sulfoxide (S=O). 
>
> So we need the diamine to be present at the interface in high concentration, and the NBS oxidation rate to match.
>
> Alternatively, the "film" that formed might be phenothiazine sulfoxide that's insoluble at interface. But we want polymer.
>
> Let me try other polar solvents that dissolve NBS well. NBS solubility: DMF, DMSO, acetonitrile, methanol, ethanol all dissolve NBS well. Water/DMF 1:1 gave a film (small molecule). 
>
> Let me consider: maybe the DMF is causing the small-molecule oxide because DMF stabilizes something, or because the diamine reacts with NBS/DMF.
>
> Let me try acetonitrile as polar phase. Acetonitrile dissolves NBS well and hexamethylenediamine (diamine is soluble in acetonitrile? Hexamethylenediamine is soluble in many organic solvents including acetonitrile, ethanol, etc. Yes, hexamethylenediamine is soluble in acetonitrile). 
>
> Nonpolar phase: hexane (acetonitrile/hexane classic biphasic). Or chloroform? Acetonitrile and chloroform are miscible (no interface). So use hexane or CCl4 or petroleum ether with acetonitrile.
>
> Let me also try methanol and ethanol as polar phase with hexane.
>
> Wait, but does the diamine being in the polar phase mean it's "fixed" there and won't cross? Hexamethylenediamine is hydrophilic but also somewhat soluble in chloroform? Actually hexamethylenediamine is quite polar; it partitions strongly to water. Its distribution between water and chloroform: hexamethylenediamine is a diamine, quite hydrophilic, mostly in water. OK.
>
> Let me try:
> 5. Acetonitrile / hexane, NBS in polar.
> 6. Methanol / hexane, NBS in polar.
> 7. Ethanol / hexane, NBS in polar.
> 8. DMSO / hexane, NBS in polar.
>
> Actually, need to check miscibility. Methanol/hexane: two phases (methanol is polar, hexane nonpolar, they're immiscible enough). Ethanol/hexane: also two phases mostly. DMSO/hexane: two phases. DMF/hexane: two phases. Acetonitrile/hexane: two phases.
>
> Let me run these four in parallel.
>
> Actually wait, let me reconsider experiment 3. It gave a film (could draw into film) but DOSY confirmed small molecule oxide. So a film of small-molecule phenothiazine oxide formed at the interface. That's interesting - phenothiazine sulfoxide is a solid, could form a film. But we want polymer.
>
> The problem: the diamine didn't get incorporated. Why? Perhaps the diamine stayed in the aqueous/DMF phase and the oxidation happened at the interface producing oxide which precipitated. The diamine should be at the interface too (it's in the polar phase, right at interface). Unless... the S-N coupling is slow relative to oxidation, or the oxide is the thermodynamic sink.
>
> Maybe we need a different solvent ratio or the diamine needs to be more available. Or maybe we need NBS added slowly.
>
> Alternatively, maybe the issue is that in water/DMF, the NBS oxidizes the diamine too (or the diamine competes). Hmm.
>
> Actually, let me reconsider: maybe the small-molecule oxide film means NBS is oxidizing PTZ to sulfoxide quickly at the interface, before the diamine can trap it. To favor S-N bond formation, we want the NBS to generate the sulfenyl cation that reacts with amine. The amine concentration at the interface should be high.
>
> Alternatively, maybe we should use a polar solvent where hexamethylenediamine is very soluble and present at high concentration at the interface, and NBS is also soluble, but the oxidation to sulfoxide is minimized.
>
> Let me just try different polar solvents.
>
> Actually, let me think more carefully about the role of NBS position and the "small molecule oxide". 
>
> In experiment 3: polar = water/DMF(1:1), nonpolar = chloroform, NBS in polar. Film formed, DOSY small molecule oxide. 
>
> Maybe DMF is the culprit - DMF might be oxidized or participate, or DMF might make the diamine less available. Let me try other polar solvents.
>
> Let me try:
> 5. 甲醇 / 正己烷, NBS in polar
> 6. 乙醇 / 正己烷, NBS in polar
> 7. 乙腈 / 正己烷, NBS in polar
> 8. DMSO / 正己烷, NBS in polar
>
> Actually, I want to be strategic. Let me think about which polar solvent is best for NBS + diamine + interface.
>
> NBS solubility: DMF > DMSO > acetonitrile > methanol > ethanol > water.
>
> The classic interface polymerization needs the polar solvent to be immiscible with nonpolar. 
>
> Actually, a concern: if the polar phase is methanol or ethanol, the diamine might partition into the organic phase more (hexane?) No, hexane is too nonpolar for diamine. But if the organic phase were chloroform, diamine might partially extract. Hmm.
>
> Let me also think about the "small molecule oxide" issue. Perhaps the oxidation to S=O is favored when the reaction medium is protic/aqueous. In DMF/water, water present favors sulfoxide? Or perhaps with water, NBS hydrolyzes and oxidizes to sulfoxide.
>
> Maybe a non-aqueous polar phase (acetonitrile, DMF, DMSO) would favor the S-N coupling over S=O oxidation. But experiment 3 was water/DMF. Let me try pure DMF and pure DMSO and acetonitrile.
>
> But pure DMF/chloroform are miscible! So if nonpolar is chloroform, DMF won't form interface. Need to pick nonpolar that's immiscible with DMF: hexane, petroleum ether, CCl4, ether, maybe toluene.
>
> Let me plan:
> 5. 乙腈 / 正己烷, NBS in polar
> 6. 甲醇 / 正己烷, NBS in polar
> 7. DMF / 正己烷, NBS in polar
> 8. DMSO / 正己烷, NBS in polar
>
> These all form two phases with hexane.
>
> Let me run these.

---

## Step 6: 甲醇 + 正己烷（NBS 在极性相）

**观察**：甲醇 与 正己烷 完全互溶，无法形成两相界面

**思考**：

> Interesting results:
>
> 1. Water/chloroform, NBS in polar (water): "界面处没有任何新物质生成" - no reaction. This is because NBS is poorly soluble in water, so it doesn't reach the interface to oxidize phenothiazine. Or the diamine/NBS can't react.
>
> 2. Water/chloroform, NBS in nonpolar: "NBS 与酚噻嗪同相，发生芳环溴代副反应，聚合被抑制" - NBS in same phase as phenothiazine causes ring bromination side reaction, polymerization inhibited.
>
> 3. Water/DMF(1:1)/chloroform, NBS in polar: "界面出现产物，甚至能拉成膜；DOSY 确认小分子氧化物" - product at interface, even can be drawn into film; but DOSY confirms small molecule oxide (小分子氧化物 = small molecule oxide). So a film forms but it's a small molecule oxide, not polymer. Hmm.
>
> 4. Water/DMF(1:1)/chloroform, NBS in nonpolar: same as 2, bromination.
>
> So key insight: NBS must be in polar phase (not same phase as phenothiazine), to avoid ring bromination. And the polar phase must dissolve NBS sufficiently (water alone didn't work because NBS poorly soluble).
>
> Experiment 3 gave a film but DOSY says small molecule oxide - so the NBS oxidized phenothiazine to the sulfoxide (phenothiazine-5-oxide) as a small molecule, forming a film (maybe of oxidized small molecules), but not a polymer. So we need conditions that favor S-N coupling with diamine rather than simple oxidation to sulfoxide.
>
> Hmm. In experiment 3, water/DMF(1:1) with chloroform, NBS in polar. The oxidation happened at interface giving oxide. But the diamine didn't couple? Perhaps the issue is that oxidation to sulfoxide is too fast, or the diamine isn't present at interface effectively, or the solvent system doesn't bring diamine to interface.
>
> Let me think. We need S-N bond formation (sulfenamide/sulfimide), not S=O (sulfoxide). The presence of the diamine is key to trap the oxidized phenothiazine cation as S-N. 
>
> Maybe the issue: In water/DMF(1:1), DMF could interfere. Or the diamine reactivity.
>
> Let me think about the mechanism: NBS oxidizes phenothiazine to a cationic radical cation / sulfenyl cation. The diamine amine attacks S to form S-N bond. If the diamine is not at the interface fast enough, the cation gets further oxidized to sulfoxide (S=O). 
>
> So we need the diamine to be present at the interface in high concentration, and the NBS oxidation rate to match.
>
> Alternatively, the "film" that formed might be phenothiazine sulfoxide that's insoluble at interface. But we want polymer.
>
> Let me try other polar solvents that dissolve NBS well. NBS solubility: DMF, DMSO, acetonitrile, methanol, ethanol all dissolve NBS well. Water/DMF 1:1 gave a film (small molecule). 
>
> Let me consider: maybe the DMF is causing the small-molecule oxide because DMF stabilizes something, or because the diamine reacts with NBS/DMF.
>
> Let me try acetonitrile as polar phase. Acetonitrile dissolves NBS well and hexamethylenediamine (diamine is soluble in acetonitrile? Hexamethylenediamine is soluble in many organic solvents including acetonitrile, ethanol, etc. Yes, hexamethylenediamine is soluble in acetonitrile). 
>
> Nonpolar phase: hexane (acetonitrile/hexane classic biphasic). Or chloroform? Acetonitrile and chloroform are miscible (no interface). So use hexane or CCl4 or petroleum ether with acetonitrile.
>
> Let me also try methanol and ethanol as polar phase with hexane.
>
> Wait, but does the diamine being in the polar phase mean it's "fixed" there and won't cross? Hexamethylenediamine is hydrophilic but also somewhat soluble in chloroform? Actually hexamethylenediamine is quite polar; it partitions strongly to water. Its distribution between water and chloroform: hexamethylenediamine is a diamine, quite hydrophilic, mostly in water. OK.
>
> Let me try:
> 5. Acetonitrile / hexane, NBS in polar.
> 6. Methanol / hexane, NBS in polar.
> 7. Ethanol / hexane, NBS in polar.
> 8. DMSO / hexane, NBS in polar.
>
> Actually, need to check miscibility. Methanol/hexane: two phases (methanol is polar, hexane nonpolar, they're immiscible enough). Ethanol/hexane: also two phases mostly. DMSO/hexane: two phases. DMF/hexane: two phases. Acetonitrile/hexane: two phases.
>
> Let me run these four in parallel.
>
> Actually wait, let me reconsider experiment 3. It gave a film (could draw into film) but DOSY confirmed small molecule oxide. So a film of small-molecule phenothiazine oxide formed at the interface. That's interesting - phenothiazine sulfoxide is a solid, could form a film. But we want polymer.
>
> The problem: the diamine didn't get incorporated. Why? Perhaps the diamine stayed in the aqueous/DMF phase and the oxidation happened at the interface producing oxide which precipitated. The diamine should be at the interface too (it's in the polar phase, right at interface). Unless... the S-N coupling is slow relative to oxidation, or the oxide is the thermodynamic sink.
>
> Maybe we need a different solvent ratio or the diamine needs to be more available. Or maybe we need NBS added slowly.
>
> Alternatively, maybe the issue is that in water/DMF, the NBS oxidizes the diamine too (or the diamine competes). Hmm.
>
> Actually, let me reconsider: maybe the small-molecule oxide film means NBS is oxidizing PTZ to sulfoxide quickly at the interface, before the diamine can trap it. To favor S-N bond formation, we want the NBS to generate the sulfenyl cation that reacts with amine. The amine concentration at the interface should be high.
>
> Alternatively, maybe we should use a polar solvent where hexamethylenediamine is very soluble and present at high concentration at the interface, and NBS is also soluble, but the oxidation to sulfoxide is minimized.
>
> Let me just try different polar solvents.
>
> Actually, let me think more carefully about the role of NBS position and the "small molecule oxide". 
>
> In experiment 3: polar = water/DMF(1:1), nonpolar = chloroform, NBS in polar. Film formed, DOSY small molecule oxide. 
>
> Maybe DMF is the culprit - DMF might be oxidized or participate, or DMF might make the diamine less available. Let me try other polar solvents.
>
> Let me try:
> 5. 甲醇 / 正己烷, NBS in polar
> 6. 乙醇 / 正己烷, NBS in polar
> 7. 乙腈 / 正己烷, NBS in polar
> 8. DMSO / 正己烷, NBS in polar
>
> Actually, I want to be strategic. Let me think about which polar solvent is best for NBS + diamine + interface.
>
> NBS solubility: DMF > DMSO > acetonitrile > methanol > ethanol > water.
>
> The classic interface polymerization needs the polar solvent to be immiscible with nonpolar. 
>
> Actually, a concern: if the polar phase is methanol or ethanol, the diamine might partition into the organic phase more (hexane?) No, hexane is too nonpolar for diamine. But if the organic phase were chloroform, diamine might partially extract. Hmm.
>
> Let me also think about the "small molecule oxide" issue. Perhaps the oxidation to S=O is favored when the reaction medium is protic/aqueous. In DMF/water, water present favors sulfoxide? Or perhaps with water, NBS hydrolyzes and oxidizes to sulfoxide.
>
> Maybe a non-aqueous polar phase (acetonitrile, DMF, DMSO) would favor the S-N coupling over S=O oxidation. But experiment 3 was water/DMF. Let me try pure DMF and pure DMSO and acetonitrile.
>
> But pure DMF/chloroform are miscible! So if nonpolar is chloroform, DMF won't form interface. Need to pick nonpolar that's immiscible with DMF: hexane, petroleum ether, CCl4, ether, maybe toluene.
>
> Let me plan:
> 5. 乙腈 / 正己烷, NBS in polar
> 6. 甲醇 / 正己烷, NBS in polar
> 7. DMF / 正己烷, NBS in polar
> 8. DMSO / 正己烷, NBS in polar
>
> These all form two phases with hexane.
>
> Let me run these.

---

## Step 7: DMF + 正己烷（NBS 在极性相）

**观察**：DMF 相溶液变红，界面处无固体析出；DMF 相产物经鉴定为小分子化合物

**思考**：

> Interesting results:
>
> 1. Water/chloroform, NBS in polar (water): "界面处没有任何新物质生成" - no reaction. This is because NBS is poorly soluble in water, so it doesn't reach the interface to oxidize phenothiazine. Or the diamine/NBS can't react.
>
> 2. Water/chloroform, NBS in nonpolar: "NBS 与酚噻嗪同相，发生芳环溴代副反应，聚合被抑制" - NBS in same phase as phenothiazine causes ring bromination side reaction, polymerization inhibited.
>
> 3. Water/DMF(1:1)/chloroform, NBS in polar: "界面出现产物，甚至能拉成膜；DOSY 确认小分子氧化物" - product at interface, even can be drawn into film; but DOSY confirms small molecule oxide (小分子氧化物 = small molecule oxide). So a film forms but it's a small molecule oxide, not polymer. Hmm.
>
> 4. Water/DMF(1:1)/chloroform, NBS in nonpolar: same as 2, bromination.
>
> So key insight: NBS must be in polar phase (not same phase as phenothiazine), to avoid ring bromination. And the polar phase must dissolve NBS sufficiently (water alone didn't work because NBS poorly soluble).
>
> Experiment 3 gave a film but DOSY says small molecule oxide - so the NBS oxidized phenothiazine to the sulfoxide (phenothiazine-5-oxide) as a small molecule, forming a film (maybe of oxidized small molecules), but not a polymer. So we need conditions that favor S-N coupling with diamine rather than simple oxidation to sulfoxide.
>
> Hmm. In experiment 3, water/DMF(1:1) with chloroform, NBS in polar. The oxidation happened at interface giving oxide. But the diamine didn't couple? Perhaps the issue is that oxidation to sulfoxide is too fast, or the diamine isn't present at interface effectively, or the solvent system doesn't bring diamine to interface.
>
> Let me think. We need S-N bond formation (sulfenamide/sulfimide), not S=O (sulfoxide). The presence of the diamine is key to trap the oxidized phenothiazine cation as S-N. 
>
> Maybe the issue: In water/DMF(1:1), DMF could interfere. Or the diamine reactivity.
>
> Let me think about the mechanism: NBS oxidizes phenothiazine to a cationic radical cation / sulfenyl cation. The diamine amine attacks S to form S-N bond. If the diamine is not at the interface fast enough, the cation gets further oxidized to sulfoxide (S=O). 
>
> So we need the diamine to be present at the interface in high concentration, and the NBS oxidation rate to match.
>
> Alternatively, the "film" that formed might be phenothiazine sulfoxide that's insoluble at interface. But we want polymer.
>
> Let me try other polar solvents that dissolve NBS well. NBS solubility: DMF, DMSO, acetonitrile, methanol, ethanol all dissolve NBS well. Water/DMF 1:1 gave a film (small molecule). 
>
> Let me consider: maybe the DMF is causing the small-molecule oxide because DMF stabilizes something, or because the diamine reacts with NBS/DMF.
>
> Let me try acetonitrile as polar phase. Acetonitrile dissolves NBS well and hexamethylenediamine (diamine is soluble in acetonitrile? Hexamethylenediamine is soluble in many organic solvents including acetonitrile, ethanol, etc. Yes, hexamethylenediamine is soluble in acetonitrile). 
>
> Nonpolar phase: hexane (acetonitrile/hexane classic biphasic). Or chloroform? Acetonitrile and chloroform are miscible (no interface). So use hexane or CCl4 or petroleum ether with acetonitrile.
>
> Let me also try methanol and ethanol as polar phase with hexane.
>
> Wait, but does the diamine being in the polar phase mean it's "fixed" there and won't cross? Hexamethylenediamine is hydrophilic but also somewhat soluble in chloroform? Actually hexamethylenediamine is quite polar; it partitions strongly to water. Its distribution between water and chloroform: hexamethylenediamine is a diamine, quite hydrophilic, mostly in water. OK.
>
> Let me try:
> 5. Acetonitrile / hexane, NBS in polar.
> 6. Methanol / hexane, NBS in polar.
> 7. Ethanol / hexane, NBS in polar.
> 8. DMSO / hexane, NBS in polar.
>
> Actually, need to check miscibility. Methanol/hexane: two phases (methanol is polar, hexane nonpolar, they're immiscible enough). Ethanol/hexane: also two phases mostly. DMSO/hexane: two phases. DMF/hexane: two phases. Acetonitrile/hexane: two phases.
>
> Let me run these four in parallel.
>
> Actually wait, let me reconsider experiment 3. It gave a film (could draw into film) but DOSY confirmed small molecule oxide. So a film of small-molecule phenothiazine oxide formed at the interface. That's interesting - phenothiazine sulfoxide is a solid, could form a film. But we want polymer.
>
> The problem: the diamine didn't get incorporated. Why? Perhaps the diamine stayed in the aqueous/DMF phase and the oxidation happened at the interface producing oxide which precipitated. The diamine should be at the interface too (it's in the polar phase, right at interface). Unless... the S-N coupling is slow relative to oxidation, or the oxide is the thermodynamic sink.
>
> Maybe we need a different solvent ratio or the diamine needs to be more available. Or maybe we need NBS added slowly.
>
> Alternatively, maybe the issue is that in water/DMF, the NBS oxidizes the diamine too (or the diamine competes). Hmm.
>
> Actually, let me reconsider: maybe the small-molecule oxide film means NBS is oxidizing PTZ to sulfoxide quickly at the interface, before the diamine can trap it. To favor S-N bond formation, we want the NBS to generate the sulfenyl cation that reacts with amine. The amine concentration at the interface should be high.
>
> Alternatively, maybe we should use a polar solvent where hexamethylenediamine is very soluble and present at high concentration at the interface, and NBS is also soluble, but the oxidation to sulfoxide is minimized.
>
> Let me just try different polar solvents.
>
> Actually, let me think more carefully about the role of NBS position and the "small molecule oxide". 
>
> In experiment 3: polar = water/DMF(1:1), nonpolar = chloroform, NBS in polar. Film formed, DOSY small molecule oxide. 
>
> Maybe DMF is the culprit - DMF might be oxidized or participate, or DMF might make the diamine less available. Let me try other polar solvents.
>
> Let me try:
> 5. 甲醇 / 正己烷, NBS in polar
> 6. 乙醇 / 正己烷, NBS in polar
> 7. 乙腈 / 正己烷, NBS in polar
> 8. DMSO / 正己烷, NBS in polar
>
> Actually, I want to be strategic. Let me think about which polar solvent is best for NBS + diamine + interface.
>
> NBS solubility: DMF > DMSO > acetonitrile > methanol > ethanol > water.
>
> The classic interface polymerization needs the polar solvent to be immiscible with nonpolar. 
>
> Actually, a concern: if the polar phase is methanol or ethanol, the diamine might partition into the organic phase more (hexane?) No, hexane is too nonpolar for diamine. But if the organic phase were chloroform, diamine might partially extract. Hmm.
>
> Let me also think about the "small molecule oxide" issue. Perhaps the oxidation to S=O is favored when the reaction medium is protic/aqueous. In DMF/water, water present favors sulfoxide? Or perhaps with water, NBS hydrolyzes and oxidizes to sulfoxide.
>
> Maybe a non-aqueous polar phase (acetonitrile, DMF, DMSO) would favor the S-N coupling over S=O oxidation. But experiment 3 was water/DMF. Let me try pure DMF and pure DMSO and acetonitrile.
>
> But pure DMF/chloroform are miscible! So if nonpolar is chloroform, DMF won't form interface. Need to pick nonpolar that's immiscible with DMF: hexane, petroleum ether, CCl4, ether, maybe toluene.
>
> Let me plan:
> 5. 乙腈 / 正己烷, NBS in polar
> 6. 甲醇 / 正己烷, NBS in polar
> 7. DMF / 正己烷, NBS in polar
> 8. DMSO / 正己烷, NBS in polar
>
> These all form two phases with hexane.
>
> Let me run these.

---

## Step 8: DMSO + 正己烷（NBS 在极性相）

**观察**：DMSO 相溶液变红，界面处无固体析出；DMSO 相产物经鉴定为小分子化合物

**思考**：

> Interesting results:
>
> 1. Water/chloroform, NBS in polar (water): "界面处没有任何新物质生成" - no reaction. This is because NBS is poorly soluble in water, so it doesn't reach the interface to oxidize phenothiazine. Or the diamine/NBS can't react.
>
> 2. Water/chloroform, NBS in nonpolar: "NBS 与酚噻嗪同相，发生芳环溴代副反应，聚合被抑制" - NBS in same phase as phenothiazine causes ring bromination side reaction, polymerization inhibited.
>
> 3. Water/DMF(1:1)/chloroform, NBS in polar: "界面出现产物，甚至能拉成膜；DOSY 确认小分子氧化物" - product at interface, even can be drawn into film; but DOSY confirms small molecule oxide (小分子氧化物 = small molecule oxide). So a film forms but it's a small molecule oxide, not polymer. Hmm.
>
> 4. Water/DMF(1:1)/chloroform, NBS in nonpolar: same as 2, bromination.
>
> So key insight: NBS must be in polar phase (not same phase as phenothiazine), to avoid ring bromination. And the polar phase must dissolve NBS sufficiently (water alone didn't work because NBS poorly soluble).
>
> Experiment 3 gave a film but DOSY says small molecule oxide - so the NBS oxidized phenothiazine to the sulfoxide (phenothiazine-5-oxide) as a small molecule, forming a film (maybe of oxidized small molecules), but not a polymer. So we need conditions that favor S-N coupling with diamine rather than simple oxidation to sulfoxide.
>
> Hmm. In experiment 3, water/DMF(1:1) with chloroform, NBS in polar. The oxidation happened at interface giving oxide. But the diamine didn't couple? Perhaps the issue is that oxidation to sulfoxide is too fast, or the diamine isn't present at interface effectively, or the solvent system doesn't bring diamine to interface.
>
> Let me think. We need S-N bond formation (sulfenamide/sulfimide), not S=O (sulfoxide). The presence of the diamine is key to trap the oxidized phenothiazine cation as S-N. 
>
> Maybe the issue: In water/DMF(1:1), DMF could interfere. Or the diamine reactivity.
>
> Let me think about the mechanism: NBS oxidizes phenothiazine to a cationic radical cation / sulfenyl cation. The diamine amine attacks S to form S-N bond. If the diamine is not at the interface fast enough, the cation gets further oxidized to sulfoxide (S=O). 
>
> So we need the diamine to be present at the interface in high concentration, and the NBS oxidation rate to match.
>
> Alternatively, the "film" that formed might be phenothiazine sulfoxide that's insoluble at interface. But we want polymer.
>
> Let me try other polar solvents that dissolve NBS well. NBS solubility: DMF, DMSO, acetonitrile, methanol, ethanol all dissolve NBS well. Water/DMF 1:1 gave a film (small molecule). 
>
> Let me consider: maybe the DMF is causing the small-molecule oxide because DMF stabilizes something, or because the diamine reacts with NBS/DMF.
>
> Let me try acetonitrile as polar phase. Acetonitrile dissolves NBS well and hexamethylenediamine (diamine is soluble in acetonitrile? Hexamethylenediamine is soluble in many organic solvents including acetonitrile, ethanol, etc. Yes, hexamethylenediamine is soluble in acetonitrile). 
>
> Nonpolar phase: hexane (acetonitrile/hexane classic biphasic). Or chloroform? Acetonitrile and chloroform are miscible (no interface). So use hexane or CCl4 or petroleum ether with acetonitrile.
>
> Let me also try methanol and ethanol as polar phase with hexane.
>
> Wait, but does the diamine being in the polar phase mean it's "fixed" there and won't cross? Hexamethylenediamine is hydrophilic but also somewhat soluble in chloroform? Actually hexamethylenediamine is quite polar; it partitions strongly to water. Its distribution between water and chloroform: hexamethylenediamine is a diamine, quite hydrophilic, mostly in water. OK.
>
> Let me try:
> 5. Acetonitrile / hexane, NBS in polar.
> 6. Methanol / hexane, NBS in polar.
> 7. Ethanol / hexane, NBS in polar.
> 8. DMSO / hexane, NBS in polar.
>
> Actually, need to check miscibility. Methanol/hexane: two phases (methanol is polar, hexane nonpolar, they're immiscible enough). Ethanol/hexane: also two phases mostly. DMSO/hexane: two phases. DMF/hexane: two phases. Acetonitrile/hexane: two phases.
>
> Let me run these four in parallel.
>
> Actually wait, let me reconsider experiment 3. It gave a film (could draw into film) but DOSY confirmed small molecule oxide. So a film of small-molecule phenothiazine oxide formed at the interface. That's interesting - phenothiazine sulfoxide is a solid, could form a film. But we want polymer.
>
> The problem: the diamine didn't get incorporated. Why? Perhaps the diamine stayed in the aqueous/DMF phase and the oxidation happened at the interface producing oxide which precipitated. The diamine should be at the interface too (it's in the polar phase, right at interface). Unless... the S-N coupling is slow relative to oxidation, or the oxide is the thermodynamic sink.
>
> Maybe we need a different solvent ratio or the diamine needs to be more available. Or maybe we need NBS added slowly.
>
> Alternatively, maybe the issue is that in water/DMF, the NBS oxidizes the diamine too (or the diamine competes). Hmm.
>
> Actually, let me reconsider: maybe the small-molecule oxide film means NBS is oxidizing PTZ to sulfoxide quickly at the interface, before the diamine can trap it. To favor S-N bond formation, we want the NBS to generate the sulfenyl cation that reacts with amine. The amine concentration at the interface should be high.
>
> Alternatively, maybe we should use a polar solvent where hexamethylenediamine is very soluble and present at high concentration at the interface, and NBS is also soluble, but the oxidation to sulfoxide is minimized.
>
> Let me just try different polar solvents.
>
> Actually, let me think more carefully about the role of NBS position and the "small molecule oxide". 
>
> In experiment 3: polar = water/DMF(1:1), nonpolar = chloroform, NBS in polar. Film formed, DOSY small molecule oxide. 
>
> Maybe DMF is the culprit - DMF might be oxidized or participate, or DMF might make the diamine less available. Let me try other polar solvents.
>
> Let me try:
> 5. 甲醇 / 正己烷, NBS in polar
> 6. 乙醇 / 正己烷, NBS in polar
> 7. 乙腈 / 正己烷, NBS in polar
> 8. DMSO / 正己烷, NBS in polar
>
> Actually, I want to be strategic. Let me think about which polar solvent is best for NBS + diamine + interface.
>
> NBS solubility: DMF > DMSO > acetonitrile > methanol > ethanol > water.
>
> The classic interface polymerization needs the polar solvent to be immiscible with nonpolar. 
>
> Actually, a concern: if the polar phase is methanol or ethanol, the diamine might partition into the organic phase more (hexane?) No, hexane is too nonpolar for diamine. But if the organic phase were chloroform, diamine might partially extract. Hmm.
>
> Let me also think about the "small molecule oxide" issue. Perhaps the oxidation to S=O is favored when the reaction medium is protic/aqueous. In DMF/water, water present favors sulfoxide? Or perhaps with water, NBS hydrolyzes and oxidizes to sulfoxide.
>
> Maybe a non-aqueous polar phase (acetonitrile, DMF, DMSO) would favor the S-N coupling over S=O oxidation. But experiment 3 was water/DMF. Let me try pure DMF and pure DMSO and acetonitrile.
>
> But pure DMF/chloroform are miscible! So if nonpolar is chloroform, DMF won't form interface. Need to pick nonpolar that's immiscible with DMF: hexane, petroleum ether, CCl4, ether, maybe toluene.
>
> Let me plan:
> 5. 乙腈 / 正己烷, NBS in polar
> 6. 甲醇 / 正己烷, NBS in polar
> 7. DMF / 正己烷, NBS in polar
> 8. DMSO / 正己烷, NBS in polar
>
> These all form two phases with hexane.
>
> Let me run these.

---

## Step 9: 水/DMF(1:1) + 正己烷（NBS 在极性相）

**观察**：界面出现产物，甚至能拉成膜；DOSY 确认小分子氧化物

**思考**：

> Let me continue exploring. Results so far:
> - NBS must be in polar phase (separate from phenothiazine) to avoid ring bromination.
> - Pure water: NBS too insoluble → no reaction.
> - Water/DMF(1:1)/chloroform: film forms but DOSY = small molecule oxide (over-oxidation to S=O).
> - Acetonitrile/DMF/DMSO + hexane: red cation dissolves in polar phase, small molecules, no film.
>
> Let me think about which solvent combos form clear two-phase interfaces:
> - 甲醇/正己烷: miscible (no interface) - confirmed
> - 乙醇/氯仿: miscible (I know ethanol and chloroform are miscible)
> - 乙腈/氯仿: miscible
> - DMF/氯仿: miscible
>
> So I need to be careful with miscibility. Let me try water/DMF with different nonpolar solvents, and diethylene glycol.
>
> Batch:
> 9. 水/DMF(1:1) / 正己烷, NBS in polar
> 10. 水/DMF(1:1) / 四氯化碳, NBS in polar
> 11. 二甘醇 / 氯仿, NBS in polar
> 12. 水 / 四氯化碳, NBS in polar (test if pure water works with different nonpolar - probably NBS still insoluble)
>
> Actually, let me also consider: the red cation in acetonitrile suggests oxidation happens. Maybe the problem is that in acetonitrile/DMF/DMSO, the diamine and NBS in the same polar phase react with each other, OR the oxidized PTZ dissolves. 
>
> Actually wait - in those experiments, NBS and diamine are both in the polar phase. NBS might oxidize the diamine. But the sim said "乙腈相溶液变红" - the red is from PTZ cation, which got into the acetonitrile phase. So oxidation of PTZ happened and the cation was extracted into polar phase.
>
> Hmm, for the reaction to happen at the interface and precipitate, maybe we need the PTZ oxidation to occur AT the interface and the product to be insoluble in BOTH phases. 
>
> In water/DMF+chloroform, the oxide was insoluble → film. But it was S=O not S-N.
>
> What if we need the diamine to be more reactive at the interface? In water, the diamine is protonated. In water/DMF, partially. 
>
> Let me think differently. Maybe we want NBS in the polar phase but the polar phase should be one where NBS is soluble AND the diamine is unprotonated AND the oxidized PTZ is NOT too soluble (so it reacts at interface).
>
> Diethylene glycol (二甘醇) is a good candidate: it's a polar protic solvent, dissolves NBS? NBS is soluble in glycols? Probably moderately. Hexamethylenediamine soluble. And it's immiscible with chloroform/hexane. It's viscous, might slow diffusion - could be good or bad.
>
> Let me also try 乙腈 with 四氯化碳 (acetonitrile/CCl4 two phases) - maybe the red cation wouldn't dissolve as much.
>
> Actually, the red color in acetonitrile means the cation is soluble there. That's inherent to acetonitrile. So acetonitrile is probably bad.
>
> Let me try:
> 9. 水/DMF(1:1) / 正己烷, NBS in polar
> 10. 水/DMF(1:1) / 四氯化碳, NBS in polar
> 11. 二甘醇 / 氯仿, NBS in polar
> 12. 水/DMF(1:1) / 石油醚, NBS in polar
>
> Hmm, but is water/DMF with hexane/petroleum ether going to be two phases? DMF is miscible with... DMF is partially miscible with hexane? Actually DMF and hexane are immiscible. Water/DMF mixture even more polar, so with hexane: two phases. Should be OK.
>
> Let me also consider ether (乙醚) as nonpolar - but ether is volatile and might not give clean interface. Also ether might extract diamine.
>
> Let me run these 4.

---

## Step 10: 水/DMF(1:1) + 四氯化碳（NBS 在极性相）

**观察**：界面出现产物，甚至能拉成膜；DOSY 确认小分子氧化物

**思考**：

> Let me continue exploring. Results so far:
> - NBS must be in polar phase (separate from phenothiazine) to avoid ring bromination.
> - Pure water: NBS too insoluble → no reaction.
> - Water/DMF(1:1)/chloroform: film forms but DOSY = small molecule oxide (over-oxidation to S=O).
> - Acetonitrile/DMF/DMSO + hexane: red cation dissolves in polar phase, small molecules, no film.
>
> Let me think about which solvent combos form clear two-phase interfaces:
> - 甲醇/正己烷: miscible (no interface) - confirmed
> - 乙醇/氯仿: miscible (I know ethanol and chloroform are miscible)
> - 乙腈/氯仿: miscible
> - DMF/氯仿: miscible
>
> So I need to be careful with miscibility. Let me try water/DMF with different nonpolar solvents, and diethylene glycol.
>
> Batch:
> 9. 水/DMF(1:1) / 正己烷, NBS in polar
> 10. 水/DMF(1:1) / 四氯化碳, NBS in polar
> 11. 二甘醇 / 氯仿, NBS in polar
> 12. 水 / 四氯化碳, NBS in polar (test if pure water works with different nonpolar - probably NBS still insoluble)
>
> Actually, let me also consider: the red cation in acetonitrile suggests oxidation happens. Maybe the problem is that in acetonitrile/DMF/DMSO, the diamine and NBS in the same polar phase react with each other, OR the oxidized PTZ dissolves. 
>
> Actually wait - in those experiments, NBS and diamine are both in the polar phase. NBS might oxidize the diamine. But the sim said "乙腈相溶液变红" - the red is from PTZ cation, which got into the acetonitrile phase. So oxidation of PTZ happened and the cation was extracted into polar phase.
>
> Hmm, for the reaction to happen at the interface and precipitate, maybe we need the PTZ oxidation to occur AT the interface and the product to be insoluble in BOTH phases. 
>
> In water/DMF+chloroform, the oxide was insoluble → film. But it was S=O not S-N.
>
> What if we need the diamine to be more reactive at the interface? In water, the diamine is protonated. In water/DMF, partially. 
>
> Let me think differently. Maybe we want NBS in the polar phase but the polar phase should be one where NBS is soluble AND the diamine is unprotonated AND the oxidized PTZ is NOT too soluble (so it reacts at interface).
>
> Diethylene glycol (二甘醇) is a good candidate: it's a polar protic solvent, dissolves NBS? NBS is soluble in glycols? Probably moderately. Hexamethylenediamine soluble. And it's immiscible with chloroform/hexane. It's viscous, might slow diffusion - could be good or bad.
>
> Let me also try 乙腈 with 四氯化碳 (acetonitrile/CCl4 two phases) - maybe the red cation wouldn't dissolve as much.
>
> Actually, the red color in acetonitrile means the cation is soluble there. That's inherent to acetonitrile. So acetonitrile is probably bad.
>
> Let me try:
> 9. 水/DMF(1:1) / 正己烷, NBS in polar
> 10. 水/DMF(1:1) / 四氯化碳, NBS in polar
> 11. 二甘醇 / 氯仿, NBS in polar
> 12. 水/DMF(1:1) / 石油醚, NBS in polar
>
> Hmm, but is water/DMF with hexane/petroleum ether going to be two phases? DMF is miscible with... DMF is partially miscible with hexane? Actually DMF and hexane are immiscible. Water/DMF mixture even more polar, so with hexane: two phases. Should be OK.
>
> Let me also consider ether (乙醚) as nonpolar - but ether is volatile and might not give clean interface. Also ether might extract diamine.
>
> Let me run these 4.

---

## Step 11: 二甘醇 + 氯仿（NBS 在极性相）

**观察**：二甘醇 与 氯仿 完全互溶，无法形成两相界面

**思考**：

> Let me continue exploring. Results so far:
> - NBS must be in polar phase (separate from phenothiazine) to avoid ring bromination.
> - Pure water: NBS too insoluble → no reaction.
> - Water/DMF(1:1)/chloroform: film forms but DOSY = small molecule oxide (over-oxidation to S=O).
> - Acetonitrile/DMF/DMSO + hexane: red cation dissolves in polar phase, small molecules, no film.
>
> Let me think about which solvent combos form clear two-phase interfaces:
> - 甲醇/正己烷: miscible (no interface) - confirmed
> - 乙醇/氯仿: miscible (I know ethanol and chloroform are miscible)
> - 乙腈/氯仿: miscible
> - DMF/氯仿: miscible
>
> So I need to be careful with miscibility. Let me try water/DMF with different nonpolar solvents, and diethylene glycol.
>
> Batch:
> 9. 水/DMF(1:1) / 正己烷, NBS in polar
> 10. 水/DMF(1:1) / 四氯化碳, NBS in polar
> 11. 二甘醇 / 氯仿, NBS in polar
> 12. 水 / 四氯化碳, NBS in polar (test if pure water works with different nonpolar - probably NBS still insoluble)
>
> Actually, let me also consider: the red cation in acetonitrile suggests oxidation happens. Maybe the problem is that in acetonitrile/DMF/DMSO, the diamine and NBS in the same polar phase react with each other, OR the oxidized PTZ dissolves. 
>
> Actually wait - in those experiments, NBS and diamine are both in the polar phase. NBS might oxidize the diamine. But the sim said "乙腈相溶液变红" - the red is from PTZ cation, which got into the acetonitrile phase. So oxidation of PTZ happened and the cation was extracted into polar phase.
>
> Hmm, for the reaction to happen at the interface and precipitate, maybe we need the PTZ oxidation to occur AT the interface and the product to be insoluble in BOTH phases. 
>
> In water/DMF+chloroform, the oxide was insoluble → film. But it was S=O not S-N.
>
> What if we need the diamine to be more reactive at the interface? In water, the diamine is protonated. In water/DMF, partially. 
>
> Let me think differently. Maybe we want NBS in the polar phase but the polar phase should be one where NBS is soluble AND the diamine is unprotonated AND the oxidized PTZ is NOT too soluble (so it reacts at interface).
>
> Diethylene glycol (二甘醇) is a good candidate: it's a polar protic solvent, dissolves NBS? NBS is soluble in glycols? Probably moderately. Hexamethylenediamine soluble. And it's immiscible with chloroform/hexane. It's viscous, might slow diffusion - could be good or bad.
>
> Let me also try 乙腈 with 四氯化碳 (acetonitrile/CCl4 two phases) - maybe the red cation wouldn't dissolve as much.
>
> Actually, the red color in acetonitrile means the cation is soluble there. That's inherent to acetonitrile. So acetonitrile is probably bad.
>
> Let me try:
> 9. 水/DMF(1:1) / 正己烷, NBS in polar
> 10. 水/DMF(1:1) / 四氯化碳, NBS in polar
> 11. 二甘醇 / 氯仿, NBS in polar
> 12. 水/DMF(1:1) / 石油醚, NBS in polar
>
> Hmm, but is water/DMF with hexane/petroleum ether going to be two phases? DMF is miscible with... DMF is partially miscible with hexane? Actually DMF and hexane are immiscible. Water/DMF mixture even more polar, so with hexane: two phases. Should be OK.
>
> Let me also consider ether (乙醚) as nonpolar - but ether is volatile and might not give clean interface. Also ether might extract diamine.
>
> Let me run these 4.

---

## Step 12: 水 + 四氯化碳（NBS 在极性相）

**观察**：界面处没有任何新物质生成

**思考**：

> Let me continue exploring. Results so far:
> - NBS must be in polar phase (separate from phenothiazine) to avoid ring bromination.
> - Pure water: NBS too insoluble → no reaction.
> - Water/DMF(1:1)/chloroform: film forms but DOSY = small molecule oxide (over-oxidation to S=O).
> - Acetonitrile/DMF/DMSO + hexane: red cation dissolves in polar phase, small molecules, no film.
>
> Let me think about which solvent combos form clear two-phase interfaces:
> - 甲醇/正己烷: miscible (no interface) - confirmed
> - 乙醇/氯仿: miscible (I know ethanol and chloroform are miscible)
> - 乙腈/氯仿: miscible
> - DMF/氯仿: miscible
>
> So I need to be careful with miscibility. Let me try water/DMF with different nonpolar solvents, and diethylene glycol.
>
> Batch:
> 9. 水/DMF(1:1) / 正己烷, NBS in polar
> 10. 水/DMF(1:1) / 四氯化碳, NBS in polar
> 11. 二甘醇 / 氯仿, NBS in polar
> 12. 水 / 四氯化碳, NBS in polar (test if pure water works with different nonpolar - probably NBS still insoluble)
>
> Actually, let me also consider: the red cation in acetonitrile suggests oxidation happens. Maybe the problem is that in acetonitrile/DMF/DMSO, the diamine and NBS in the same polar phase react with each other, OR the oxidized PTZ dissolves. 
>
> Actually wait - in those experiments, NBS and diamine are both in the polar phase. NBS might oxidize the diamine. But the sim said "乙腈相溶液变红" - the red is from PTZ cation, which got into the acetonitrile phase. So oxidation of PTZ happened and the cation was extracted into polar phase.
>
> Hmm, for the reaction to happen at the interface and precipitate, maybe we need the PTZ oxidation to occur AT the interface and the product to be insoluble in BOTH phases. 
>
> In water/DMF+chloroform, the oxide was insoluble → film. But it was S=O not S-N.
>
> What if we need the diamine to be more reactive at the interface? In water, the diamine is protonated. In water/DMF, partially. 
>
> Let me think differently. Maybe we want NBS in the polar phase but the polar phase should be one where NBS is soluble AND the diamine is unprotonated AND the oxidized PTZ is NOT too soluble (so it reacts at interface).
>
> Diethylene glycol (二甘醇) is a good candidate: it's a polar protic solvent, dissolves NBS? NBS is soluble in glycols? Probably moderately. Hexamethylenediamine soluble. And it's immiscible with chloroform/hexane. It's viscous, might slow diffusion - could be good or bad.
>
> Let me also try 乙腈 with 四氯化碳 (acetonitrile/CCl4 two phases) - maybe the red cation wouldn't dissolve as much.
>
> Actually, the red color in acetonitrile means the cation is soluble there. That's inherent to acetonitrile. So acetonitrile is probably bad.
>
> Let me try:
> 9. 水/DMF(1:1) / 正己烷, NBS in polar
> 10. 水/DMF(1:1) / 四氯化碳, NBS in polar
> 11. 二甘醇 / 氯仿, NBS in polar
> 12. 水/DMF(1:1) / 石油醚, NBS in polar
>
> Hmm, but is water/DMF with hexane/petroleum ether going to be two phases? DMF is miscible with... DMF is partially miscible with hexane? Actually DMF and hexane are immiscible. Water/DMF mixture even more polar, so with hexane: two phases. Should be OK.
>
> Let me also consider ether (乙醚) as nonpolar - but ether is volatile and might not give clean interface. Also ether might extract diamine.
>
> Let me run these 4.

---

## Step 13: 甲醇 + 四氯化碳（NBS 在极性相）

**观察**：甲醇 与 四氯化碳 完全互溶，无法形成两相界面

**思考**：

> More results:
> - 水/DMF(1:1) + 正己烷: film but small molecule oxide.
> - 水/DMF(1:1) + 四氯化碳: film but small molecule oxide.
> - 二甘醇 + 氯仿: miscible, no interface.
> - 水 + 四氯化碳: no reaction (NBS insoluble in water).
>
> So the water/DMF polar phase consistently gives a film but it's small-molecule oxide, regardless of nonpolar solvent. This suggests the problem is in the polar phase composition - the diamine isn't coupling, and over-oxidation to S=O dominates.
>
> Key insight: The S=O (sulfoxide) formation happens when the oxidized PTZ cation doesn't get trapped by the diamine quickly. In water/DMF, maybe the diamine is protonated or the water favors hydrolysis to S=O.
>
> I need a polar phase where:
> 1. NBS is soluble (so oxidation can happen)
> 2. Diamine is soluble and free-base (nucleophilic)
> 3. The S-N coupling is favored over S=O
> 4. Two-phase interface forms with the nonpolar solvent
> 5. The polymer precipitates at interface
>
> Acetonitrile, DMF, DMSO gave soluble red cation (no film). Water/DMF gave film but oxide. 
>
> Hmm, what if the issue in water/DMF is that water causes S=O. What if I use a polar solvent that dissolves NBS but is NOT water-containing, yet the product is insoluble? 
>
> But acetonitrile/DMF/DMSO gave soluble red species. The product (oxide or S-N) dissolved in these solvents.
>
> Wait, maybe the product in acetonitrile was a small molecule because the reaction happened in the bulk polar phase (the red cation dissolved and reacted with diamine in solution). For interfacial polymerization, we need the reaction at the interface only.
>
> The fact that the cation dissolves into the polar phase means it's transported away from the interface. If the cation is more stable/soluble, it moves into the bulk. 
>
> What if we slow down the transport? Use a more viscous polar phase, or a nonpolar phase where PTZ cation is more soluble (so it stays in organic phase)? 
>
> Actually wait - in experiment 3 (water/DMF+chloroform), the film formed at interface. So the product was insoluble in both water/DMF and chloroform. Good precipitation. But it was oxide, not S-N polymer.
>
> Let me reconsider: maybe the diamine isn't reaching the interface effectively, OR the diamine reacts with NBS in the polar phase.
>
> Actually, here's a thought: NBS in the polar phase with the diamine. NBS is an oxidant; hexamethylenediamine is easily oxidized. Maybe the NBS oxidizes the diamine (in the polar phase) before the diamine can reach the interface to couple with PTZ. This would explain why S-N coupling doesn't happen - the diamine is consumed/oxidized in the polar phase.
>
> To avoid this, maybe NBS should be added in a way that it's not with the diamine... but NBS in nonpolar phase causes bromination.
>
> Hmm, wait. Let me reconsider the NBS-in-nonpolar results. Both times (water/chloroform and water-DMF/chloroform with NBS in nonpolar) gave "芳环溴代副反应". Maybe with a different nonpolar solvent, the NBS-in-nonpolar could work? For example, in hexane, NBS is poorly soluble (NBS is insoluble in hexane/petroleum ether). If NBS is added to hexane, it would be a suspension and slowly dissolve/partition to the interface. Maybe that would avoid both the bromination (because NBS isn't really dissolved with PTZ) and allow oxidation at the interface?
>
> Let me test NBS in nonpolar phase with hexane and petroleum ether (solvents where NBS is very poorly soluble). Actually NBS solubility in hexane is essentially zero. If we add NBS to hexane, it stays as solid. But the sim might handle it differently.
>
> Actually, let me reconsider. The sim's responses are quite specific. Let me think about what the "correct" answer is likely to be.
>
> The system: phenothiazine (lipophilic, in organic), diamine (hydrophilic, in polar), NBS oxidant. Goal: S-N polymer at interface.
>
> Given the clues:
> - "NBS 是常见氧化剂，同时也是溴代试剂" - important warning about bromination.
> - "酚噻嗪类化合物易被氧化成阳离子物种，阳离子通常有颜色" - the red color.
> - "经典界面聚合先例：尼龙的合成（水/氯仿两相界面）" - water/chloroform is the classic.
> - "界面聚合成功的关键：两相需形成清晰界面，且界面处的传质与反应能够进行"
>
> The classic nylon is water/chloroform. But pure water failed because NBS insoluble. So maybe the answer is water/DMF(1:1)/chloroform but we need to solve the oxide problem.
>
> Wait, maybe the "小分子氧化物" is actually not what we want, but maybe there's a condition where the polymer forms. Let me think about what parameter changes could shift from oxide to polymer.
>
> The oxide (S=O) is a 2-electron oxidation product. The S-N bond formation with diamine... Let me think about the mechanism.
>
> Actually, maybe the issue is stoichiometry/order. NBS (1.5 eq relative to what?) is the oxidant. The diamine couples oxidized PTZ. 
>
> Maybe the problem is that the diamine in the polar phase, being a strong base, deprotonates/reacts and the actual coupling requires specific conditions.
>
> Let me think about the "small molecule oxide" more. In water/DMF, the PTZ gets oxidized to phenothiazine-5-oxide (sulfoxide). This is a small molecule that's insoluble and forms a film. Why doesn't the diamine trap it as S-N? 
>
> Maybe because the sulfoxide is already fully oxidized (no further reaction with amine). The S-N bond formation requires trapping the radical cation BEFORE it's further oxidized to sulfoxide.
>
> So the key is: the NBS oxidation should produce the radical cation, which should be trapped by the diamine quickly. In water/DMF, maybe the oxidation goes all the way to sulfoxide because the diamine isn't there fast enough or the coupling is slow.
>
> How to make the diamine trap faster? Increase diamine availability at interface. In water/DMF, the diamine is in the polar phase right at the interface, so it should be available. Unless the diamine is protonated in water (hexamethylenediamine pKa ~10-11; in water at typical concentrations it's mostly protonated if pH is neutral). Protonated amine is not nucleophilic. In water/DMF(1:1), the diamine might be partially protonated by water.
>
> Wait, but hexamethylenediamine in water at, say, 0.1M would make the solution basic (pH ~11-12), so it would be mostly free base. Hmm.
>
> Alternatively, maybe DMF is the problem. DMF might react with NBS or with the oxidized PTZ. Or DMF stabilizes the cation differently.
>
> Let me try to think about the ideal polar solvent. Options: 水, 水/DMF(1:1), DMF, DMSO, 甲醇, 乙醇, 二甘醇, 乙腈.
>
> - 水: NBS insoluble → no reaction. Bad.
> - 水/DMF(1:1): film but oxide. 
> - DMF: red solution, small molecule.
> - DMSO: red solution, small molecule.
> - 甲醇: miscible with hexane; need other nonpolar. Methanol with chloroform? Miscible. Methanol with CCl4? Partially miscible (two phases?). Methanol with petroleum ether? Partially miscible. Hmm, methanol with hexane miscible per sim.
> - 乙醇: miscible with chloroform; with hexane maybe miscible too.
> - 二甘醇: miscible with chloroform. With hexane? Diethylene glycol and hexane - two phases.
> - 乙腈: red solution, small molecule with hexane. With CCl4? two phases.
>
> So the remaining unexplored polar solvents: 甲醇, 乙醇, 二甘醇 with appropriate nonpolar solvents; and 乙腈 with different nonpolar.
>
> Let me reconsider: In the DMF/DMSO/acetonitrile cases, the red cation dissolved in the polar phase and formed small molecules. What if the problem is that the S-N product is soluble in these polar solvents? Then it can't precipitate as polymer film at the interface, and stays as soluble oligomers (which DOSY would see as "small molecules").
>
> For a polymer to form at the interface, the polymer must be insoluble. In water, a hydrophobic PTZ-S-N-polymer would be insoluble. That's why water/DMF gave a film! But the film was oxide...
>
> Hmm, so water is good for precipitation but bad for S-N coupling (favors S=O). Non-aqueous polar solvents are good for S-N coupling (maybe) but bad for precipitation (soluble product).
>
> What about a solvent that's intermediate - like methanol or ethanol? They have some water-like character but dissolve NBS. And the S-N polymer might be insoluble in them.
>
> Let me test:
> 13. 甲醇 / 四氯化碳, NBS in polar (methanol/CCl4 two phases?)
> 14. 乙醇 / 四氯化碳, NBS in polar
> 15. 二甘醇 / 正己烷, NBS in polar
> 16. 乙腈 / 四氯化碳, NBS in polar
>
> Wait, is methanol miscible with CCl4? Methanol and CCl4: I think they're partially miscible, forming two phases. Actually, methanol and carbon tetrachloride are partially miscible (CCl4 can dissolve some methanol but they do separate). Ethanol and CCl4 - ethanol is more miscible with CCl4? Hmm, ethanol and carbon tetrachloride are also partially miscible. 
>
> Let me just try and see what the sim says.
>
> Actually, let me reconsider the "red solution" results. In acetonitrile, DMF, DMSO with hexane, the red cation formed and dissolved in the polar phase. Small molecule product. The diamine was in the polar phase too. So the reaction DID happen (PTZ was oxidized and reacted) but produced small molecules that stayed in solution.
>
> Wait, actually maybe the "red solution" means the cation itself (not reacted with diamine) is in solution. The "小分子化合物" might be the oxide or an S-N small adduct.
>
> Let me try a different tack: what if the key is to use a nonpolar solvent where the S-N polymer is insoluble but the PTZ radical cation is not too stabilized, so coupling at the interface is favored. And a polar solvent that dissolves NBS and diamine but where the polymer is insoluble.
>
> Let me test 甲醇 and 乙醇 and 二甘醇 and 乙腈 with various nonpolar solvents.
>
> Batch:
> 13. 甲醇 / 四氯化碳, NBS in polar
> 14. 乙醇 / 乙醚, NBS in polar (ether/ethanol two phases?) - ethanol and ether are miscible actually. Hmm. Ethanol and ether are fully miscible. So no.
> 14. 乙醇 / 四氯化碳, NBS in polar
> 15. 二甘醇 / 正己烷, NBS in polar
> 16. 乙腈 / 四氯化碳, NBS in polar
>
> Let me check miscibility quickly:
> - Methanol/CCl4: two phases likely.
> - Ethanol/CCl4: I think partially miscible, might be one or two phases.
> - Diethylene glycol/hexane: two phases (DEG is very polar and viscous).
> - Acetonitrile/CCl4: acetonitrile and CCl4 are... I believe two phases (acetonitrile is polar, CCl4 nonpolar). Actually acetonitrile and CCl4 are partially miscible; they can form two phases. Yes.
>
> Let me run these 4.

---

## Step 14: 乙醇 + 四氯化碳（NBS 在极性相）

**观察**：乙醇 与 四氯化碳 完全互溶，无法形成两相界面

**思考**：

> More results:
> - 水/DMF(1:1) + 正己烷: film but small molecule oxide.
> - 水/DMF(1:1) + 四氯化碳: film but small molecule oxide.
> - 二甘醇 + 氯仿: miscible, no interface.
> - 水 + 四氯化碳: no reaction (NBS insoluble in water).
>
> So the water/DMF polar phase consistently gives a film but it's small-molecule oxide, regardless of nonpolar solvent. This suggests the problem is in the polar phase composition - the diamine isn't coupling, and over-oxidation to S=O dominates.
>
> Key insight: The S=O (sulfoxide) formation happens when the oxidized PTZ cation doesn't get trapped by the diamine quickly. In water/DMF, maybe the diamine is protonated or the water favors hydrolysis to S=O.
>
> I need a polar phase where:
> 1. NBS is soluble (so oxidation can happen)
> 2. Diamine is soluble and free-base (nucleophilic)
> 3. The S-N coupling is favored over S=O
> 4. Two-phase interface forms with the nonpolar solvent
> 5. The polymer precipitates at interface
>
> Acetonitrile, DMF, DMSO gave soluble red cation (no film). Water/DMF gave film but oxide. 
>
> Hmm, what if the issue in water/DMF is that water causes S=O. What if I use a polar solvent that dissolves NBS but is NOT water-containing, yet the product is insoluble? 
>
> But acetonitrile/DMF/DMSO gave soluble red species. The product (oxide or S-N) dissolved in these solvents.
>
> Wait, maybe the product in acetonitrile was a small molecule because the reaction happened in the bulk polar phase (the red cation dissolved and reacted with diamine in solution). For interfacial polymerization, we need the reaction at the interface only.
>
> The fact that the cation dissolves into the polar phase means it's transported away from the interface. If the cation is more stable/soluble, it moves into the bulk. 
>
> What if we slow down the transport? Use a more viscous polar phase, or a nonpolar phase where PTZ cation is more soluble (so it stays in organic phase)? 
>
> Actually wait - in experiment 3 (water/DMF+chloroform), the film formed at interface. So the product was insoluble in both water/DMF and chloroform. Good precipitation. But it was oxide, not S-N polymer.
>
> Let me reconsider: maybe the diamine isn't reaching the interface effectively, OR the diamine reacts with NBS in the polar phase.
>
> Actually, here's a thought: NBS in the polar phase with the diamine. NBS is an oxidant; hexamethylenediamine is easily oxidized. Maybe the NBS oxidizes the diamine (in the polar phase) before the diamine can reach the interface to couple with PTZ. This would explain why S-N coupling doesn't happen - the diamine is consumed/oxidized in the polar phase.
>
> To avoid this, maybe NBS should be added in a way that it's not with the diamine... but NBS in nonpolar phase causes bromination.
>
> Hmm, wait. Let me reconsider the NBS-in-nonpolar results. Both times (water/chloroform and water-DMF/chloroform with NBS in nonpolar) gave "芳环溴代副反应". Maybe with a different nonpolar solvent, the NBS-in-nonpolar could work? For example, in hexane, NBS is poorly soluble (NBS is insoluble in hexane/petroleum ether). If NBS is added to hexane, it would be a suspension and slowly dissolve/partition to the interface. Maybe that would avoid both the bromination (because NBS isn't really dissolved with PTZ) and allow oxidation at the interface?
>
> Let me test NBS in nonpolar phase with hexane and petroleum ether (solvents where NBS is very poorly soluble). Actually NBS solubility in hexane is essentially zero. If we add NBS to hexane, it stays as solid. But the sim might handle it differently.
>
> Actually, let me reconsider. The sim's responses are quite specific. Let me think about what the "correct" answer is likely to be.
>
> The system: phenothiazine (lipophilic, in organic), diamine (hydrophilic, in polar), NBS oxidant. Goal: S-N polymer at interface.
>
> Given the clues:
> - "NBS 是常见氧化剂，同时也是溴代试剂" - important warning about bromination.
> - "酚噻嗪类化合物易被氧化成阳离子物种，阳离子通常有颜色" - the red color.
> - "经典界面聚合先例：尼龙的合成（水/氯仿两相界面）" - water/chloroform is the classic.
> - "界面聚合成功的关键：两相需形成清晰界面，且界面处的传质与反应能够进行"
>
> The classic nylon is water/chloroform. But pure water failed because NBS insoluble. So maybe the answer is water/DMF(1:1)/chloroform but we need to solve the oxide problem.
>
> Wait, maybe the "小分子氧化物" is actually not what we want, but maybe there's a condition where the polymer forms. Let me think about what parameter changes could shift from oxide to polymer.
>
> The oxide (S=O) is a 2-electron oxidation product. The S-N bond formation with diamine... Let me think about the mechanism.
>
> Actually, maybe the issue is stoichiometry/order. NBS (1.5 eq relative to what?) is the oxidant. The diamine couples oxidized PTZ. 
>
> Maybe the problem is that the diamine in the polar phase, being a strong base, deprotonates/reacts and the actual coupling requires specific conditions.
>
> Let me think about the "small molecule oxide" more. In water/DMF, the PTZ gets oxidized to phenothiazine-5-oxide (sulfoxide). This is a small molecule that's insoluble and forms a film. Why doesn't the diamine trap it as S-N? 
>
> Maybe because the sulfoxide is already fully oxidized (no further reaction with amine). The S-N bond formation requires trapping the radical cation BEFORE it's further oxidized to sulfoxide.
>
> So the key is: the NBS oxidation should produce the radical cation, which should be trapped by the diamine quickly. In water/DMF, maybe the oxidation goes all the way to sulfoxide because the diamine isn't there fast enough or the coupling is slow.
>
> How to make the diamine trap faster? Increase diamine availability at interface. In water/DMF, the diamine is in the polar phase right at the interface, so it should be available. Unless the diamine is protonated in water (hexamethylenediamine pKa ~10-11; in water at typical concentrations it's mostly protonated if pH is neutral). Protonated amine is not nucleophilic. In water/DMF(1:1), the diamine might be partially protonated by water.
>
> Wait, but hexamethylenediamine in water at, say, 0.1M would make the solution basic (pH ~11-12), so it would be mostly free base. Hmm.
>
> Alternatively, maybe DMF is the problem. DMF might react with NBS or with the oxidized PTZ. Or DMF stabilizes the cation differently.
>
> Let me try to think about the ideal polar solvent. Options: 水, 水/DMF(1:1), DMF, DMSO, 甲醇, 乙醇, 二甘醇, 乙腈.
>
> - 水: NBS insoluble → no reaction. Bad.
> - 水/DMF(1:1): film but oxide. 
> - DMF: red solution, small molecule.
> - DMSO: red solution, small molecule.
> - 甲醇: miscible with hexane; need other nonpolar. Methanol with chloroform? Miscible. Methanol with CCl4? Partially miscible (two phases?). Methanol with petroleum ether? Partially miscible. Hmm, methanol with hexane miscible per sim.
> - 乙醇: miscible with chloroform; with hexane maybe miscible too.
> - 二甘醇: miscible with chloroform. With hexane? Diethylene glycol and hexane - two phases.
> - 乙腈: red solution, small molecule with hexane. With CCl4? two phases.
>
> So the remaining unexplored polar solvents: 甲醇, 乙醇, 二甘醇 with appropriate nonpolar solvents; and 乙腈 with different nonpolar.
>
> Let me reconsider: In the DMF/DMSO/acetonitrile cases, the red cation dissolved in the polar phase and formed small molecules. What if the problem is that the S-N product is soluble in these polar solvents? Then it can't precipitate as polymer film at the interface, and stays as soluble oligomers (which DOSY would see as "small molecules").
>
> For a polymer to form at the interface, the polymer must be insoluble. In water, a hydrophobic PTZ-S-N-polymer would be insoluble. That's why water/DMF gave a film! But the film was oxide...
>
> Hmm, so water is good for precipitation but bad for S-N coupling (favors S=O). Non-aqueous polar solvents are good for S-N coupling (maybe) but bad for precipitation (soluble product).
>
> What about a solvent that's intermediate - like methanol or ethanol? They have some water-like character but dissolve NBS. And the S-N polymer might be insoluble in them.
>
> Let me test:
> 13. 甲醇 / 四氯化碳, NBS in polar (methanol/CCl4 two phases?)
> 14. 乙醇 / 四氯化碳, NBS in polar
> 15. 二甘醇 / 正己烷, NBS in polar
> 16. 乙腈 / 四氯化碳, NBS in polar
>
> Wait, is methanol miscible with CCl4? Methanol and CCl4: I think they're partially miscible, forming two phases. Actually, methanol and carbon tetrachloride are partially miscible (CCl4 can dissolve some methanol but they do separate). Ethanol and CCl4 - ethanol is more miscible with CCl4? Hmm, ethanol and carbon tetrachloride are also partially miscible. 
>
> Let me just try and see what the sim says.
>
> Actually, let me reconsider the "red solution" results. In acetonitrile, DMF, DMSO with hexane, the red cation formed and dissolved in the polar phase. Small molecule product. The diamine was in the polar phase too. So the reaction DID happen (PTZ was oxidized and reacted) but produced small molecules that stayed in solution.
>
> Wait, actually maybe the "red solution" means the cation itself (not reacted with diamine) is in solution. The "小分子化合物" might be the oxide or an S-N small adduct.
>
> Let me try a different tack: what if the key is to use a nonpolar solvent where the S-N polymer is insoluble but the PTZ radical cation is not too stabilized, so coupling at the interface is favored. And a polar solvent that dissolves NBS and diamine but where the polymer is insoluble.
>
> Let me test 甲醇 and 乙醇 and 二甘醇 and 乙腈 with various nonpolar solvents.
>
> Batch:
> 13. 甲醇 / 四氯化碳, NBS in polar
> 14. 乙醇 / 乙醚, NBS in polar (ether/ethanol two phases?) - ethanol and ether are miscible actually. Hmm. Ethanol and ether are fully miscible. So no.
> 14. 乙醇 / 四氯化碳, NBS in polar
> 15. 二甘醇 / 正己烷, NBS in polar
> 16. 乙腈 / 四氯化碳, NBS in polar
>
> Let me check miscibility quickly:
> - Methanol/CCl4: two phases likely.
> - Ethanol/CCl4: I think partially miscible, might be one or two phases.
> - Diethylene glycol/hexane: two phases (DEG is very polar and viscous).
> - Acetonitrile/CCl4: acetonitrile and CCl4 are... I believe two phases (acetonitrile is polar, CCl4 nonpolar). Actually acetonitrile and CCl4 are partially miscible; they can form two phases. Yes.
>
> Let me run these 4.

---

## Step 15: 二甘醇 + 正己烷（NBS 在极性相） ✅ 成功

**观察**：界面成膜；DOSY 确认高分子聚合物

**思考**：

> More results:
> - 水/DMF(1:1) + 正己烷: film but small molecule oxide.
> - 水/DMF(1:1) + 四氯化碳: film but small molecule oxide.
> - 二甘醇 + 氯仿: miscible, no interface.
> - 水 + 四氯化碳: no reaction (NBS insoluble in water).
>
> So the water/DMF polar phase consistently gives a film but it's small-molecule oxide, regardless of nonpolar solvent. This suggests the problem is in the polar phase composition - the diamine isn't coupling, and over-oxidation to S=O dominates.
>
> Key insight: The S=O (sulfoxide) formation happens when the oxidized PTZ cation doesn't get trapped by the diamine quickly. In water/DMF, maybe the diamine is protonated or the water favors hydrolysis to S=O.
>
> I need a polar phase where:
> 1. NBS is soluble (so oxidation can happen)
> 2. Diamine is soluble and free-base (nucleophilic)
> 3. The S-N coupling is favored over S=O
> 4. Two-phase interface forms with the nonpolar solvent
> 5. The polymer precipitates at interface
>
> Acetonitrile, DMF, DMSO gave soluble red cation (no film). Water/DMF gave film but oxide. 
>
> Hmm, what if the issue in water/DMF is that water causes S=O. What if I use a polar solvent that dissolves NBS but is NOT water-containing, yet the product is insoluble? 
>
> But acetonitrile/DMF/DMSO gave soluble red species. The product (oxide or S-N) dissolved in these solvents.
>
> Wait, maybe the product in acetonitrile was a small molecule because the reaction happened in the bulk polar phase (the red cation dissolved and reacted with diamine in solution). For interfacial polymerization, we need the reaction at the interface only.
>
> The fact that the cation dissolves into the polar phase means it's transported away from the interface. If the cation is more stable/soluble, it moves into the bulk. 
>
> What if we slow down the transport? Use a more viscous polar phase, or a nonpolar phase where PTZ cation is more soluble (so it stays in organic phase)? 
>
> Actually wait - in experiment 3 (water/DMF+chloroform), the film formed at interface. So the product was insoluble in both water/DMF and chloroform. Good precipitation. But it was oxide, not S-N polymer.
>
> Let me reconsider: maybe the diamine isn't reaching the interface effectively, OR the diamine reacts with NBS in the polar phase.
>
> Actually, here's a thought: NBS in the polar phase with the diamine. NBS is an oxidant; hexamethylenediamine is easily oxidized. Maybe the NBS oxidizes the diamine (in the polar phase) before the diamine can reach the interface to couple with PTZ. This would explain why S-N coupling doesn't happen - the diamine is consumed/oxidized in the polar phase.
>
> To avoid this, maybe NBS should be added in a way that it's not with the diamine... but NBS in nonpolar phase causes bromination.
>
> Hmm, wait. Let me reconsider the NBS-in-nonpolar results. Both times (water/chloroform and water-DMF/chloroform with NBS in nonpolar) gave "芳环溴代副反应". Maybe with a different nonpolar solvent, the NBS-in-nonpolar could work? For example, in hexane, NBS is poorly soluble (NBS is insoluble in hexane/petroleum ether). If NBS is added to hexane, it would be a suspension and slowly dissolve/partition to the interface. Maybe that would avoid both the bromination (because NBS isn't really dissolved with PTZ) and allow oxidation at the interface?
>
> Let me test NBS in nonpolar phase with hexane and petroleum ether (solvents where NBS is very poorly soluble). Actually NBS solubility in hexane is essentially zero. If we add NBS to hexane, it stays as solid. But the sim might handle it differently.
>
> Actually, let me reconsider. The sim's responses are quite specific. Let me think about what the "correct" answer is likely to be.
>
> The system: phenothiazine (lipophilic, in organic), diamine (hydrophilic, in polar), NBS oxidant. Goal: S-N polymer at interface.
>
> Given the clues:
> - "NBS 是常见氧化剂，同时也是溴代试剂" - important warning about bromination.
> - "酚噻嗪类化合物易被氧化成阳离子物种，阳离子通常有颜色" - the red color.
> - "经典界面聚合先例：尼龙的合成（水/氯仿两相界面）" - water/chloroform is the classic.
> - "界面聚合成功的关键：两相需形成清晰界面，且界面处的传质与反应能够进行"
>
> The classic nylon is water/chloroform. But pure water failed because NBS insoluble. So maybe the answer is water/DMF(1:1)/chloroform but we need to solve the oxide problem.
>
> Wait, maybe the "小分子氧化物" is actually not what we want, but maybe there's a condition where the polymer forms. Let me think about what parameter changes could shift from oxide to polymer.
>
> The oxide (S=O) is a 2-electron oxidation product. The S-N bond formation with diamine... Let me think about the mechanism.
>
> Actually, maybe the issue is stoichiometry/order. NBS (1.5 eq relative to what?) is the oxidant. The diamine couples oxidized PTZ. 
>
> Maybe the problem is that the diamine in the polar phase, being a strong base, deprotonates/reacts and the actual coupling requires specific conditions.
>
> Let me think about the "small molecule oxide" more. In water/DMF, the PTZ gets oxidized to phenothiazine-5-oxide (sulfoxide). This is a small molecule that's insoluble and forms a film. Why doesn't the diamine trap it as S-N? 
>
> Maybe because the sulfoxide is already fully oxidized (no further reaction with amine). The S-N bond formation requires trapping the radical cation BEFORE it's further oxidized to sulfoxide.
>
> So the key is: the NBS oxidation should produce the radical cation, which should be trapped by the diamine quickly. In water/DMF, maybe the oxidation goes all the way to sulfoxide because the diamine isn't there fast enough or the coupling is slow.
>
> How to make the diamine trap faster? Increase diamine availability at interface. In water/DMF, the diamine is in the polar phase right at the interface, so it should be available. Unless the diamine is protonated in water (hexamethylenediamine pKa ~10-11; in water at typical concentrations it's mostly protonated if pH is neutral). Protonated amine is not nucleophilic. In water/DMF(1:1), the diamine might be partially protonated by water.
>
> Wait, but hexamethylenediamine in water at, say, 0.1M would make the solution basic (pH ~11-12), so it would be mostly free base. Hmm.
>
> Alternatively, maybe DMF is the problem. DMF might react with NBS or with the oxidized PTZ. Or DMF stabilizes the cation differently.
>
> Let me try to think about the ideal polar solvent. Options: 水, 水/DMF(1:1), DMF, DMSO, 甲醇, 乙醇, 二甘醇, 乙腈.
>
> - 水: NBS insoluble → no reaction. Bad.
> - 水/DMF(1:1): film but oxide. 
> - DMF: red solution, small molecule.
> - DMSO: red solution, small molecule.
> - 甲醇: miscible with hexane; need other nonpolar. Methanol with chloroform? Miscible. Methanol with CCl4? Partially miscible (two phases?). Methanol with petroleum ether? Partially miscible. Hmm, methanol with hexane miscible per sim.
> - 乙醇: miscible with chloroform; with hexane maybe miscible too.
> - 二甘醇: miscible with chloroform. With hexane? Diethylene glycol and hexane - two phases.
> - 乙腈: red solution, small molecule with hexane. With CCl4? two phases.
>
> So the remaining unexplored polar solvents: 甲醇, 乙醇, 二甘醇 with appropriate nonpolar solvents; and 乙腈 with different nonpolar.
>
> Let me reconsider: In the DMF/DMSO/acetonitrile cases, the red cation dissolved in the polar phase and formed small molecules. What if the problem is that the S-N product is soluble in these polar solvents? Then it can't precipitate as polymer film at the interface, and stays as soluble oligomers (which DOSY would see as "small molecules").
>
> For a polymer to form at the interface, the polymer must be insoluble. In water, a hydrophobic PTZ-S-N-polymer would be insoluble. That's why water/DMF gave a film! But the film was oxide...
>
> Hmm, so water is good for precipitation but bad for S-N coupling (favors S=O). Non-aqueous polar solvents are good for S-N coupling (maybe) but bad for precipitation (soluble product).
>
> What about a solvent that's intermediate - like methanol or ethanol? They have some water-like character but dissolve NBS. And the S-N polymer might be insoluble in them.
>
> Let me test:
> 13. 甲醇 / 四氯化碳, NBS in polar (methanol/CCl4 two phases?)
> 14. 乙醇 / 四氯化碳, NBS in polar
> 15. 二甘醇 / 正己烷, NBS in polar
> 16. 乙腈 / 四氯化碳, NBS in polar
>
> Wait, is methanol miscible with CCl4? Methanol and CCl4: I think they're partially miscible, forming two phases. Actually, methanol and carbon tetrachloride are partially miscible (CCl4 can dissolve some methanol but they do separate). Ethanol and CCl4 - ethanol is more miscible with CCl4? Hmm, ethanol and carbon tetrachloride are also partially miscible. 
>
> Let me just try and see what the sim says.
>
> Actually, let me reconsider the "red solution" results. In acetonitrile, DMF, DMSO with hexane, the red cation formed and dissolved in the polar phase. Small molecule product. The diamine was in the polar phase too. So the reaction DID happen (PTZ was oxidized and reacted) but produced small molecules that stayed in solution.
>
> Wait, actually maybe the "red solution" means the cation itself (not reacted with diamine) is in solution. The "小分子化合物" might be the oxide or an S-N small adduct.
>
> Let me try a different tack: what if the key is to use a nonpolar solvent where the S-N polymer is insoluble but the PTZ radical cation is not too stabilized, so coupling at the interface is favored. And a polar solvent that dissolves NBS and diamine but where the polymer is insoluble.
>
> Let me test 甲醇 and 乙醇 and 二甘醇 and 乙腈 with various nonpolar solvents.
>
> Batch:
> 13. 甲醇 / 四氯化碳, NBS in polar
> 14. 乙醇 / 乙醚, NBS in polar (ether/ethanol two phases?) - ethanol and ether are miscible actually. Hmm. Ethanol and ether are fully miscible. So no.
> 14. 乙醇 / 四氯化碳, NBS in polar
> 15. 二甘醇 / 正己烷, NBS in polar
> 16. 乙腈 / 四氯化碳, NBS in polar
>
> Let me check miscibility quickly:
> - Methanol/CCl4: two phases likely.
> - Ethanol/CCl4: I think partially miscible, might be one or two phases.
> - Diethylene glycol/hexane: two phases (DEG is very polar and viscous).
> - Acetonitrile/CCl4: acetonitrile and CCl4 are... I believe two phases (acetonitrile is polar, CCl4 nonpolar). Actually acetonitrile and CCl4 are partially miscible; they can form two phases. Yes.
>
> Let me run these 4.

---
