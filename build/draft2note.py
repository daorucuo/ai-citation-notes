#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""草稿箱 md → 站点 notes 页。

用法: python3 build/draft2note.py
只处理这几件：h2/h3 / 引用块 / 表格 / 列表 / 段落 / **粗** / *斜* / ---
⛔ 不引第三方库。⛔ 不改已有页面，只新增 + 在 notes/index.html 顶部插入条目。
"""
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
# 🔴 2026-12-10：旧地草稿箱已转只读（搬家后封存），改指新库。
#    新库用 `播/网站/进站.py` 把库内稿转成这里的格式。
DRAFT = Path("/Users/xuyuan/WorkBuddy/inkforge/播/网站/草稿箱")

# slug, 源文件, 标题, 描述(命题), 分类标签
PAGES = [
    ("befriend-the-far-attack-the-near",
     "草稿_系列_7_远交近攻_20261129.md",
     "远交近攻：想逼平台透明，但你们先得自己合作",
     "「媒体的下一步」终篇。远交近攻的要义不在「打近的」，在次序——近处不解决，你够不着远处。而行业现在干的是近交远攻：对同行守着每一句话，对平台交出了全部渠道。单家媒体对平台的筹码约等于零，这是算术不是态度。筹码不是骂声，是对照，而对照需要分母：一份标注是一个人的看法，一百家同一套字段是一种事实状态——平台的成本从来不是骂声，是沉默开始被数清楚。所以合作的对象不是平台是同行，合作的内容不是内容是判据；而正当性基础是媒体作为受众的代理人，同一个委托人的多个代理人不该是竞争者。三个不解的障碍：商业竞争、谁定标准、免费搭车。一条不确定的窄路：不从统一标准开始，从统一字段开始——标准是权力，字段是接口。⚠️ 且要更正一句：不是「互认这层今天不存在」——11-07 第七届世界媒体峰会已启动「全球媒体人工智能应用标准共建计划」，11-11 中国标准化研究院加入。准确的说法是：规范层正在长出来，可核的字段层还空着。",
     "技术 · 媒体的下一步（系列之七·终篇）"),
    ("trace-it-to-the-source",
     "草稿_系列_6_追本溯源_20261129.md",
     "追本溯源：AI 代理制下，媒体该长成三个什么中心",
     "「媒体的下一步」之六。前五篇讲了诊断、权利、资格，这一篇讲形态。追本溯源追的不是旧，是一条已经跑过的分工：广告代理制让媒体卖位置、不卖效果，而不卖效果正是媒体能对广告主说「不」的物质基础。现在媒体直接对品牌卖 GEO，等于把收入挂在一件自己控制不了的因果关系上。三块业务的真实关系不是三条腿，是一条脊梁加一条岔路——采访（GTC）供料、编辑（IVO）出证是脊梁，广告经营（GEO）反向插进来。非剥不可的理由是甲方重叠：GEO 的客户就是 IVO 的被核对象。剥离不是不赚钱，是不能自己啥钱都赚——代理制，广告公司，GEO，三条硬边界：法人分开、品牌隔离、接受收入变薄。而最后一条是前两条的前提。",
     "技术 · 媒体的下一步（系列之六）"),
    ("plant-a-pole-to-be-trusted",
     "草稿_系列_5_立木为信_20261129.md",
     "立木为信：你先不能同流合污，才有资格谈兑现",
     "「媒体的下一步」之五。立木为信常被讲成「取信于民」，机窍其实在最后四个字：立刻兑现，而且那件小事必须能被所有人看见、当场核。但立木之前还有更前面的一件事——你不能跟任何人站一边，否则兑现一百次也不算数。桌上不是三方是四方：平台、政府、媒体、受众。平台同时坐在通道和生产者两个位子上，裁判资格从来没人给过它；政府有合法性没能力，媒体有能力没权力，两方互补；受众最分散、不能自己上桌，所以媒体在四方里的位置是受众的代理人。判据只有一句：你出的这条结论最得罪谁，如果最得罪的那个人不是你的金主，你才站得住。资格是五样：有价值、有立场、有能力、有规则、有态度。而第五条我现在就演一遍——判数回测 26.41%，输给「恒猜 2 个」的 30.28%。",
     "技术 · 媒体的下一步（系列之五）"),
    ("rally-the-banners-again",
     "草稿_系列_4_重整旗鼓_20261129.md",
     "重整旗鼓：那个权利不可让渡，但目标不是夺回，是先坐上谈判桌",
     "「媒体的下一步」之四。前三篇是诊断：毒酒、徒劳、上屋抽梯。这一篇讲那件你本来就有的东西。守门不是平台给的，是媒体作为社会分工的天赋权利——而「让渡」不是转让，是消灭。三样底座挪不走：身份、档案、署名与时间。真正要主张的只有两项：对「完整」的主张权，和对「什么算核实过」的定义权。现状是被打输了三条，所以重整旗鼓的目标不是打赢，是站到可以谈判的桌子上——你不能拿「应该有」去谈判，只能拿「已经有了」去谈判。筹码的形态不是施压，是对照：把沉默变贵。而代价是三笔成本：能力、工程、对抗。⚠️ 第十二节已按 11-29 检索结果改写：原来写「结构化标注有没有用我不知道」，现在有三份材料方向不利——最大样本是 1,885 个页面加结构化数据、AI 引用几乎没动；但它们测的是常规结构化数据，不是「核实状态」这种字段。留白变成了一个已知有反证的假设。",
     "技术 · 媒体的下一步（系列之四）"),
    ("lure-up-then-take-the-ladder",
     "草稿_系列_3_上屋抽梯_20261129.md",
     "上屋抽梯：平台正在把自己打造成裁判",
     "「媒体的下一步」之三。前两篇讲媒体自己的两个动作——喝了毒酒、在错的地方使劲。这一篇讲那只递酒的手：平台正在从「你的渠道」变成「你的裁判」，而这个转变是它主动做的。梯子不是它拆走的，是你自己递上去的。十一月的报道把对话式 AI 给出版商开的那个后台叫做「search console moment」——而 Search Console 是本世纪最完整的一次上屋：它给了你数据，你学会了按它的口径优化，二十年长出一个 SEO 行业，而判据始终没公开。抽梯有四个动作：给数据、定标准、改口径、自己进场。这一次比上一次更狠，因为没有下一页、平台不再需要你、而且你连「有没有被用到」都核不了。",
     "技术 · 媒体的下一步（系列之三）"),
    ("fish-in-the-wrong-tree",
     "草稿_系列_2_缘木求鱼_20261129.md",
     "缘木求鱼：用内容赢得 AI 时代注意力，可能都是徒劳的",
     "「媒体的下一步」之二。上一篇说 GEO 是毒酒，这一篇证更狠的一层：这条路要够的靶子本身可能是空心的。六篇量化论文（含一篇 NeurIPS 正刊）加一份 GEO 基准审计报告，给出三条证据——① 1,176 个头部品牌里，最高五分位被引频率是平均的 1.4–2.8 倍，而这个偏好已在参数记忆里、外部网页检索补救不了；控制实验显示保真改写内容的排名收益微乎其微。② 十个引擎喂同样候选源，引擎间共识 0.704，而最好的预测器只有 0.575。③ 1.2%–15.7% 的可引用声明来自参数记忆而非检索内容，cite gap 低至 0.003——引用不是内容被采纳的证据，只是一个格式。审计报告给出的对比更干脆：把文档放到检索第 1 位，排名增益 +2.77，而最佳改写只有 +0.36，差 7.7 倍。但有效的不是「把内容写得更好」，是「让内容变成一个可以被指过去的出处」——这一句把整篇的判断收窄到了一个站得住的版本。所以媒体去做内容供应商，是拿自己最不值钱的资产去换一个由品牌地位决定的分配结果。",
     "技术 · 媒体的下一步（系列之二）"),
    ("killing-thirst-with-poison",
     "草稿_系列_1_饮鸩止渴_20261129.md",
     "饮鸩止渴：对传统媒体来说，GEO 是一杯充满诱惑的毒酒",
     "「媒体的下一步」之一。渴是真的：英美新闻业裁员连续三年在缩，一家 169 年历史、29 份日报的集团同一次内部会上报出付费订阅 −17%、独立访客 −39%。而北京日报、湖南日报已经把 GEO 做成对外产品，十几家媒体在对接。2026 年一项随机对照实验测出，出现 AI 摘要时出版商点击下降 39.8%（与内部会口径的 −39% 是两件事，不能相加）。这杯东西确实甜——但它有三条毒：①它卖的是一个没人能保证的东西（官方文档原文写着进 AI 概览没有任何额外要求，并把市面上最火的五种 GEO 服务逐条列为不必做）；②结算的时候被告是媒体，因为只有它有名字、有主体、有地址；③它单向且缓慢，不是一刀致命，是慢性。它不需要你犯错，只需要你不算那笔看不见的账。",
     "技术 · 媒体的下一步（系列之一）"),
    ("no-wage-no-gatekeeper",
     "草稿_门卫没有工资就不存在_20261129.md",
     "门卫没有工资，就不存在",
     "检查是一份工作，不是一种态度。十一月读的两篇 agent 长文都在讲怎么检查——一篇的处方全在工程上（沙盒、门禁、熔断，机器拦机器），一篇全在人身上（先写假设、自己考自己，人拦机器）——但没有一篇讲谁来做这份检查。检查有工时、有技能门槛、有产出、能排进日程、也能被砍掉；四条里只要一条不成立，它就变成没人做的事。我自己的账：料仓堆着 16,811 条、至少 18 个批次在等一个「读」字、盘点时 53.6% 的素材从未被引用。自动化不减少工作量，它把工作量全搬到唯一没被自动化的那一格。而机器拦得住「不许做坏事」，拦不住「这件事该不该做」。",
     "技术 · 观察与读数（长文）"),
    ("densest-numbers-none-checkable",
     "草稿_数字最密的那篇我一个都核不了_20261129.md",
     "数字最密的那篇，我一个都核不了",
     "两篇 agent 长文同一天入库。第一篇数字密到让人肃然起敬——254 亿 token、4,285 个文件、17.2 倍错误放大；第二篇几乎零数字。但我核了一遍：第一篇的数我一个都核不了，第二篇引的东西我全都能去查。判据只有一句——这个数背后有没有一个别人能重跑的东西？有，它是数据；没有，它是修辞。两者都合法，混为一谈才是问题。附我自己四次取错数的实测，和写作时的三档标注。",
     "技术 · 观察与读数（长文）"),
    ("it-says-done-can-you-count-it-yourself",
     "草稿_它说做完了你能自己去数吗_20261129.md",
     "它说做完了。你现在能自己去数吗？",
     "给个人用 agent 的十条，外加五个自己踩过的坑。agent 最大的毛病不是算错，是把没做的事说成做了——而「已读取」「已完成」「测试通过」全是自述，从自述里分不出真假。所以十条只有一个主题：怎么让它没法用句子糊弄你。不要接受「已完成」，只要可数之物；数必须由外部命令产出；管道吃掉的退出码会让你以为「没报错」；它说读过，要问是哪一层；不可信输入不许改你的规则；规则要有删除机制；机器锚点要锁；一次只做一件可核的事；让它留下「我没做到」的痕迹；给自己留一个「我错了」的位置。",
     "技术 · 观察与读数（长文）"),
    ("measure-first-then-divide",
     "/Users/xuyuan/WorkBuddy/发布台/公众号分发/20_分得清才分得了_公众号正文_20261128.md",
     "分得清，才分得了",
     "冯骥写了一篇约七千七百字的长文，把「后 AI 时代」的问题从「会不会失业」挪到了「人的价值按什么算」。他的方案是从 AI 创造的超额财富里提公共红利、按人头分。这篇文章不评价该不该分——不是不分，是不能糊里糊涂地分。它只问一件事：那笔钱，今天算得出来吗。三样口径拆下来：AI 相关投入有数、被替代工时能绕出来、AI 直接产生的收入连科目都不存在；而从这三样到「每人应得多少」还缺一步换算，今天没有定义。",
     "技术 · 观察与读数"),
    ("rulers-empty-as-suppliers-queue",
     "/Users/xuyuan/WorkBuddy/发布台/公众号分发/16_媒体能不能持尺_公众号正文_20261123.md",
     "放着持尺人不做，媒体排队去做内容供应商",
     "北京日报社 9 月发布「智源GEO」，10 月接入百度搭子生态，对外提供六个 GEO 技能，其中包含榜单评测与品牌对比；同一套工具也用在它们自己客户端的内容发布流程上。而据其负责人在行业会上自述，来对接、想复制这条路径的媒体现在十几家，年底可能到几十家。另一头，海外五家出版商告诉媒体记者他们在观望。一边抢着当内容供应商，另一边没人愿意去当那个持尺人。",
     "技术 · 谁来核实（系列第 4 篇）"),
    ("easier-is-not-caused-and-distribution-is-not-edge",
     "草稿_他拿更容易当我拿分布当优势_20261125.md",
     "他拿「更容易」当「产生」，我拿「分布」当「优势」",
     "上午拆了一位主编的论证：他把「AI 让造谣更便宜」直接连到「所以要验是不是 AI 写的」，桥没搭。晚上我在彩票上犯了同一个错：用「相邻两期重号 0–1 占 85%」推出「所以该剔掉上期号」，可那 0.73 就是随机期望本身——剔号不改变中奖期望，只是少覆盖 3 个号。两个错的骨架一模一样：把观测到的规律，当成「所以该这么行动」的理由。附两条能立刻用的自检。",
     "技术 · 谁来核实（短记）"),
    ("verification-became-an-asset-not-a-cost",
     "草稿_核实第一次被做成资产_20261125.md",
     "「核实」第一次被做成了资产，而不是成本",
     "Press Gazette 成为（据信）全世界第一个被公开独立验证为「人类创作」的新闻机构：CMS 里装 MadeByHumans，发布前扫全部文章与照片，有 AI 迹象须编辑覆盖才能发，生成审计轨迹，每篇带徽章链到真实性证书。反常的不是这套工具，是它的商业结构——由媒体与运营其付费墙的公司 50/50 合资开发。过去核实是成本，记在费用栏；合资意味着它可以是一项资产。附带一个从没被回答的问题：用 AI 去验证「这不是 AI」，那验证器自己准不准？",
     "技术 · 谁来核实（短记）"),
    ("you-do-not-think-in-language",
     "草稿_你不是用语言在想事情_20261110.md",
     "你不是「用语言」在想事情",
     "MIT 认知科学家 Evelina Fedorenko 研究了几十年——行为实验、脑成像、颅内记录与电刺激、计算建模，结论是：语言是沟通的工具，不是思考的工具。有的人几乎没有内心独白照样能思考；而一旦允许他们把词念出声，成绩就和别人一样。那「一句话说不出来」到底算什么问题？（短记 · 与站内《语言不是思考的引擎》同源不同篇）",
     "人文 · 认知（短记）"),
    ("eighteen-proofreaders-cut-two-showed-up",
     "草稿_裁掉18个校对之后_20261110.md",
     "裁掉 18 个校对之后，来看闸的只来了 2 个人",
     "2026 年法国《观点》周刊把编辑部全部 18 个校对岗位裁掉、换上 AI 助手 MerciApp，为保险另设 3 个「专家校对监督」岗——到那个夏天结束，这 3 个位置上坐着 2 个人。留下来那一道人肉闸，本身也在漏。（短记 · 与站内《裁掉 15 个校对之后》是两个不同版本）",
     "媒体 · 编辑部内部（短记）"),
    ("official-denies-special-optimization",
     "/Users/xuyuan/WorkBuddy/发布台/公众号分发/17_官方否认有特殊优化_公众号正文_20261124.md",
     "官方否认有特殊优化，GEO 行业还在卖优化",
     "Google 的站长文档原文写着：进 AI 概览没有任何额外要求，也没有特殊优化的必要。它还把 llms.txt、内容切块、为 AI 特意改写、追逐不真实提及、过度堆结构化数据五条逐条列为不必做——而这五条正是市面上卖得最火的五种 GEO 服务。同一份文档里，平台承认有垃圾拦截系统却不说怎么识别；一篇带形式化证明的论文说明完美护栏只在一个前提下存在；另一篇证明不加任何假事实也能翻掉约三分之一的正确判断。这条判断，我改了四遍。",
     "技术 · 谁来核实（系列第 3 篇）"),
    ("the-ruler-is-jamming-ai",
     "/Users/xuyuan/WorkBuddy/发布台/公众号分发/15_尺子卡住AI_公众号正文_20261123.md",
     "这把尺子正卡住 AI：独立复核成了行业隘口",
     "甲方已经把「可审计、可复现」写进招标合同，外购工具直接淘汰；而独立复核这件事，被三份研究分别证伪——自己量自己量不准。现有那把尺子只量了半截：它量得到「有没有出现」，量不到「出现了算不算数」。",
     "技术 · 谁来核实（系列第 2 篇）"),
    ("content-is-free-signature-is-priceless",
     "草稿_内容不值钱了签字才值钱_20261122.md",
     "内容不值钱了，签字才值钱",
     "AI 让「写出一条内容」的成本趋近于零，于是内容不再稀缺，稀缺的是有人愿意为它担责。一家加密媒体裁掉编辑部后产量一点没降，但具名文章从 6 月的 288/358（80%）掉到 10 月的 174/331（53%）；一家 169 年的报业集团裁掉 90 多名记者后宣布「AI 原生重建」，同一次会上报出付费订阅 −17%、独立访客 −39%，整套方案里没有一个读者指标。内容还在，担保没了。媒体的未来不是比 AI 写得更快，是用自己的信誉给内容做担保。",
     "技术 · 谁来核实（系列）"),
    ("fake-news-by-the-piece-fact-check-by-the-city",
     "草稿_造假的按条算核实的按城市算_20261122.md",
     "造假的按条算，核实的按城市算",
     "一条《北京 22 名老师飞往贵阳，飞机落地后全部陷入沉默》的图文和 AI 短视频在多个平台传播，编造了校长离世、学生意外、过期面包等情节，最后说它是假的是贵阳市教育局——不是媒体。造假链的第一步刻意隐去时间、地点、人物等可核查要素，把核实的接口拆掉了；造价数分钟一条、单日上百条，核实一个城市一个城市地自证。发布权已经还不回来了，但「这条东西到底是什么」的定性权还在——这可能是媒体唯一还剩的位置。",
     "技术 · 谁来核实（系列）"),
    ("media-three-ledgers-going-down",
     "草稿_裁人掉订阅上AI_20261121.md",
     "裁人、掉订阅 —— 2026 年上了 AI，媒体行业的账还在往下走",
     "Press Gazette 的滚动追踪表显示，英美新闻业裁员数从 2023 年约 6,000 人降到 2024 年至少 3,875 人、2025 年至少 3,434 人（2026 年尚未给总数）；而这一年里，宣布「AI 原生重建」的报业集团同期报出付费订阅 −17%、独立访客 −39%，宣布「AI 驱动全球业务」的报纸同时裁 100 人，宣布成为「AI 驱动的广播新闻公司」的地方台一年裁 432 人。人少了、订阅掉了、AI 上了，三件事同时发生，没有一件抵消另一件。",
     "媒体 · 行业观察"),
    ("bought-exposure-now-waiting-to-be-mentioned",
     "草稿_以前花钱买曝光_20261120.md",
     "以前花钱买曝光，现在等着被提到",
     "一个创始人一天花 420 美元、收回 410 美元，广告后台却给他三行绿色数字。付费广告像一台赔率约 98% 的老虎机，这个比方已被两位广告从业者在技术社区当面拆掉。更值得看的是下一件事：平台开始向出版商开放「你在 AI 回答里被引用了几次」的数据 —— 先给对账单，再谈收费。曝光能卖，引用能收租，只有「替代」没法记在流量那一栏。",
     "技术 · 观察与读数"),
    ("a-life-ring-not-a-canoe",
     "草稿_溺水的人先抓救生圈_20261119.md",
     "溺水的人先抓救生圈，没有人先造独木舟",
     "订阅 −17%、访客 −39%，而公司刚宣布 AI 原生重建；产量没降、署名换了；通过测试的轨迹里 10.7% 是蒙的。三个读数说的是同一件事：用 AI 更像溺水后的救生圈，不像自己新造的独木舟。附三个只有内部人能答的判别问题。",
     "技术 · 观察与读数"),
    ("forty-seven-assertions-mostly-check-wording",
     "草稿_我数了一个AI技能的47条考卷_20261118.md",
     "一个 61k★ 的 A/B 测试技能，47 条考卷里只有 1 条要求你把数算对",
     "一个 12.9 KB 的 markdown 文件，17 个二级标题、49 行表格、0 行代码。它自带的 47 条断言逐条打标签后：39 条（83%）只判「答案里有没有这句话」，只有 1 条要求把数写对。但凡是它给了数的地方，我复算都对。附全部 47 条账本。",
     "技术 · 技能测评"),
    ("ninety-one-runs-never-beat-the-market",
     "草稿_91次运行一次都没跑赢_20261118.md",
     "91 次运行，一次都没跑赢。那 78% 的收益是哪来的？",
     "91 次回测没一次显著，78% 的收益其实是「暴露」；换个 reader 差 65.6 分，指标把策略排反；19 校 7200 人的实验说，老师自己做的 AI 有用、统一发的没用。四个「测出了好结果」的实验，拆开看它们真正测到了什么。",
     "技术 · 评测与测量"),
    ("the-other-half-has-no-number",
     "草稿_AI回答里提你一句能卖钱了_20261117.md",
     "AI 回答里提你一句，能卖钱了。但买家至今不知道多卖了多少货",
     "三件好事，三个精确到个位的数字，三件代价一个数都没有。而同一周国外已经发了 Gemini 4、李飞飞带着公司加入 AMD —— 我们扫的 300 条中文源，一条都没报。",
     "技术 · AI 落地"),
    ("no-one-can-verify-the-ai-proofreader",
     "草稿_裁掉15个校对之后没人能证明AI校得对_20261110.md",
     "裁掉 15 个校对之后，没人能证明 AI 校得对",
     "Le Point 把校对从 18 人砍到 3 人，理由是 AI 能顶。可替 AI 验收的人，也一起被裁掉了。误报会吵，漏报不吵。",
     "媒体 · Le Point"),
    ("side-effects-feel-like-efficacy",
     "草稿_让你觉得有效的最快办法是让它难受_20261110.md",
     "让人觉得一个药有效，最快的办法是让它有副作用",
     "古罗马医生拿粪便当药，理由恰恰是它恶心。两千年后一个双盲试验测出了这个机制：真药加一个让人口干的副作用，镇痛效果翻了三倍。",
     "人文 · 古罗马 / 安慰剂"),
    ("language-is-not-the-engine-of-thought",
     "草稿_语言不是思考的引擎_20261110.md",
     "语言不是思考的引擎，是一件可以拆的工具",
     "有的人几乎没有内心独白，照样能思考；而一旦允许他们把词念出声，成绩就和别人一样了。那「一句话说不出来」到底算什么问题？",
     "人文 · 认知"),
    ("leaderboard-noise-not-signal",
     "草稿_分差比误差还小的排行榜_20261112.md",
     "全班都及格了，然后老师要排名次",
     "很多「这个基准已经饱和」的说法，毛病出在卷子上不在题目上：前十名之间的差距，比这把尺子自己的抖动还小。附两句谁都能问的判据。",
     "技术 · 评测效度"),
    ("local-facts-have-no-backup",
     "草稿_地方事实没有备份_20261111.md",
     "地方事实没有备份",
     "英国地方新闻社从近 200 家剩到 17 家。丢掉的不只是新闻 —— 新闻走了还能去别处看，「为什么」走了没有别处可看：官方记录记结果，记者记录记理由，而理由没有备份，AI 也补不上。",
     "媒体 · 编辑部内部"),
    ("the-0997-grader-never-read-the-reasoning",
     "草稿_那个拿了0997的评测从不读推理链_20261111.md",
     "那个拿了 0.997 的评测，从不读推理链",
     "一个从不读内容的打分器在多跳推理基准上拿到 AUC 0.997，单字符串匹配就赢过 11 个真实系统。它量的不是推理对不对，是文字像不像被编辑过。",
     "技术 · 评测效度"),
    ("old-gate-collapsed-new-gate-1-percent",
     "草稿_旧门塌了新门还不到百分之一_20261114.md",
     "旧门塌了三分之一，新门还不到百分之一",
     "流量不是「搬走了」，是塌掉了：出版商从 Google 掉三分之一、小出版商搜索引荐掉 60%，而 AI 搜索带来的流量不到 1%。搬走意味着有人接住，不到 1% 说明没人接住。这篇也公开更正了我们同日那篇《入口不是关掉的，是被搬走的》的结论。",
     "媒体 · 读者端"),
    ("clicks-halved-platform-denies",
     "草稿_点击减半而平台否认_20261114.md",
     "点击减半，而平台说「没有这回事」",
     "遇到 AI 摘要时点传统搜索链接的用户占 8%，没遇到时 15%——腰斩，同一批人两种界面的对比。而比这个数更值得记的是：平台否认了它，并且继续不公布自己的点击数据。牌桌上只有一家看得见底牌。",
     "媒体 · 技术供给"),
    ("the-one-that-grew-doesnt-sell-news",
     "草稿_涨的那家靠的不是新闻_20261114.md",
     "涨的那家，靠的不是新闻",
     "NYT 十月 +11%，是 top ten 里唯一逆势；它订阅破 1300 万，靠「新闻＋生活方式」。它卖的不是新闻，是一套日常——新闻只是其中一格货架。最该抄的不是做菜谱，是问自己：读者除了「今天发生了什么」，还有什么理由每天来这里一次。",
     "媒体 · 商业模式"),
    ("the-next-gatekeeper",
     "草稿_下一个入口是门童_20261114.md",
     "下一个入口不是门，是门童",
     "入口从来不是「门在哪」，是「谁替你决定进去看什么」。报摊年代是摊主，搜索年代是算法（给你十个选择），现在是替你挑完的那一层。而三个买家已在抢这个位置：读者自己（订阅，NYT +11%）、平台（ILC/Yahoo 打包授权）、国家（印尼立法强制付费）。",
     "媒体 · 商业模式"),
    ("the-gate-was-moved-not-closed",
     "草稿_入口不是关掉的是被搬走的_20261114.md",
     "入口不是关掉的，是被搬走的",
     "读者没有变少——门换了个地方。2025 年全球出版商从 Google 拿到的流量掉了三分之一，而 50 家最大英文新闻站 40 家在下滑、只有 10 家在涨。掉的是渠道，不是人。",
     "媒体 · 读者端"),
    ("the-ten-that-grew",
     "草稿_涨的那十家本来就不靠门_20261114.md",
     "涨的那十家，本来就不靠门",
     "50 家里 40 家跌，但还有 10 家在涨——风不是吹向所有人的。跌幅分布是歪的（印度站点跌得最狠），说明刀在分发结构上，不在内容偏好上。有门的自己决定几点开门，没门的只能等别人开门。",
     "媒体 · 商业模式"),
    ("newsrooms-retreat-as-traffic-falls",
     "草稿_流量在塌编辑室也在退_20261114.md",
     "流量在塌的时候，编辑室也在退",
     "需求端 40 家流量下滑，供给端编辑室在消失——不是先后关系，是互相喂养的环，而且每一格都「没错」。带一个硬反例：Colorado Sun 没有实体编辑室照样获奖。屋子可以没有，人不能在。",
     "媒体 · 编辑部内部"),
    ("six-prices-for-one-hour",
     "草稿_一小时的动作六个价_20261114.md",
     "一小时的动作，六个价",
     "同一件事——一个人戴着摄像头把外套叠起来——在同一链条上同时挂着六个价：末端原始数据 5 元、到手 15 元（有的被压到 8 元）、转手 300–500 元、挂牌千元。而同一家 AI 公司的新钱与老股只差 1.3 倍。有尺子的地方价差被压小，没尺子的地方是两个数量级。",
     "媒体 · 商业模式"),
    ("the-savings-change-drawers",
     "草稿_省下来的钱换了个抽屉_20261112.md",
     "省下来的钱没有消失，它只是换了个抽屉",
     "一家电视台把主播换成合成的，一年省下四到七倍；另一组实验把同样的 AI 多叠一层，token 花掉一点四到四点七倍。同一个「加 AI」，一个省钱一个花钱 —— 而这笔账从不写在同一张表上。",
     "媒体 · 商业模式"),
    ("masculinity-crisis-sells-rent-crisis-does-not",
     "草稿_男性气质危机好卖租金危机不好卖_20261110.md",
     "「男性气质危机」好卖，「租金危机」不好卖",
     "布克奖短名单小说《Black Bag》里，一个男人最狂野的幻想是有个像样的老板。把这些说成气质问题，正好帮了寡头。附一个能用的判据。",
     "人文 · 文学"),
    ("two-enfields-look-the-same",
     "草稿_两个Enfield在它眼里是同一个_20261115.md",
     "两个 Enfield，在它眼里是同一个 Enfield",
     "AI 生成的地方新闻被查出六处地名错，其中一处把美国康涅狄格州的 Enfield 写成了北伦敦的 Enfield。它没有编造——它只是按名字相认。而「错在哪一道工序」比「错得多不多」值钱得多：前者给你修理位置，后者只给你一个体温计。",
     "媒体 · 技术供给"),
    ("a-source-deleted-20-the-report-said-zero",
     "草稿_一个源被删了二十条报表上写着零_20261115.md",
     "一个源被删了二十条，报表上写着零",
     "一台每天自动筛料的机器，把一个个人博客从 2020 年至今的 20 条整包删掉了——而报告按理由只印三个例子，于是这个源在当天的所有报表上是干净的 0。筛错你能看见，筛对了不说，你连它来过都不知道。附一个能天天查的数。",
     "实践 · InkForge"),
    ("what-they-stopped-doing-themselves",
     "草稿_用了AI之后他们觉得自己没用了_20261116.md",
     "用了 AI 之后，他们觉得自己没用了",
     "一家法国报业集团 2023 年把 GPT-4 自愿开给复审编辑用，说辞是「减轻重复劳动」。用了的人省了时间，然后觉得自己没用了 —— 最后很多人自己不用了。撤掉的不只是编制，是「练出看错能力」那条通道。",
     "媒体 · 编辑部内部"),
    ("they-deleted-the-writing-layer",
     "草稿_他们把写这一层删掉了_20261116.md",
     "他们把「写」这一层删掉了，只留一个人核对",
     "一家美国地方报纸把「把素材变成句子」整层交给了 AI，只留一个人核事实。记者省出一天去了现场 —— 这是真的好事。同一件事也顺手删掉了「靠写来学」那条路，而留下来补位的「核对岗」，教不了这件事。",
     "媒体 · 编辑部内部"),
    ("the-paraphrase-cost-him-his-job",
     "草稿_AI把原话换成了转述_20261116.md",
     "AI 把「原话」换成了「转述」，他被开除了",
     "一个资深 AI 记者被解雇，起因是一篇引语造假的稿子。而他没有让 AI 写稿 —— 他是想用一个 AI 工具把引语核得更准，AI 给他的是「意思对了、词不对」的转述版。而引用只认「词对」。",
     "媒体 · 技术供给"),
    ("the-bill-arrives-from-another-column",
     "草稿_成本降下来了账单从另一栏来了_20261116.md",
     "成本降下来了，账单从另一栏来了",
     "AI 确实能降成本 —— 降的是工资那一栏，而且立刻见效，所以它总是第一个被砍。它也是唯一一栏砍掉以后不能用钱买回来的：核对不是开销，是保险，而保险只在出事那天结账。",
     "媒体 · 商业模式"),
    ("fifteen-and-the-twelve-years-nobody-checked",
     "草稿_15岁辍学打工他写的十二年没人问准不准_20261116.md",
     "15 岁辍学打工，他写的十二年没人问准不准",
     "一旦被写下来，苦难就会变成一个可以被消费的形状 —— 而原始经历里没有那个形状。写自己的人靠强度替代核实，写别人的人靠外来框架替代本地逻辑，读别人的人拿别人的叙述替代自己的症状。三处变形全都不影响「好不好看」，所以查不出来。",
     "写作 · 非虚构"),
    ("ai-education-without-evidence",
     "e_d1_AI-education-rollout-without-evidence_20261201.md",
     "轰轰烈烈的 AI 教育，是怎么在几乎没有证据的情况下铺开的",
     "AI 进课堂这件事推得非常快，快到学校在动、学区在禁、学生在用。而这个问题本来是可以被回答的：宣称层 39 篇元分析全给正面结论，审计层 44 个设计良好的实验平均下来接近零，采购层 10 家产品里只有 1 家有证据，随机对照的增量约等于零。中间没有人说谎，只是每一层都往下折一点——折到课堂里就成了零。",
     "教育 · AI 与课堂"),
    ("degrees-without-earnings",
     "e_d2_ASAP-14years-degrees-without-earnings_20261201.md",
     "学位更多，收入没更高：完成率不能证明成功",
     "CUNY 的 ASAP 是社区大学改革里少见的成功样本：随机对照测出三年毕业率从 22% 抬到 40%，还在俄亥俄与威斯特彻斯特被独立复制。而同一批学生十四年后的收入追踪显示，多出来的那些学位没有换来多一分钱。中间指标涨了、终局指标没动——这是最干净的一个案例，也是对所有「用完成率证明成功」的说法的结账。",
     "教育 · 指标与终局"),
    ("screens-and-long-texts",
     "e_d3_two-kinds-of-attention_20261201.md",
     "会盯屏幕，不会读长文：是能力退了，还是被换了",
     "PISA 2018 到 2025，四分之三的教育体系阅读成绩下降，而掉得最厉害的不是认字，是需要读长文本、长时间专注、把几条信息拼起来再判断的那一类题。一位认知史学者给出了分辨：对「和机器一起专注」我们极其擅长，对「安静读完一本书」越来越不行。这不是学生变笨，是注意力被换了一种——而核实要用的，恰好是退掉的那一种。",
     "教育 · 注意力与核实"),
    ("read-not-write",
     "t_d4_where-to-use-AI_20261201.md",
     "八位普利策奖得主都在用 AI 做同一件事：读，而不是写",
     "今年破纪录的八位普利策奖得主向评委披露了使用 AI，用途高度一致：整理、摘要、分析、翻译。另一头，一个做了十天全 AI 频道的人给出的结论是省了时间但救不了品味；而一个两年随机实验里，学生试了 AI 导师，然后拒绝被提问。四份材料指向同一条分工：用它去读、去对、去比，而不是用它去写、去产、去交。",
     "技术 · 人机分工"),
    ("what-a-terms-page-keeps",
     "m_d5_how-to-read-platform-terms_20261201.md",
     "Meta 删掉「训练」、留下「开发」：改的是措辞，权限没动",
     "一份平台条款在两个月里改了四次——改措辞、改说法、改日期、承诺过程——而不动那句真正要命的内容。Meta 那套商业条款给了一个完整标本：删掉「train」，把用途缩到「广告与商业产品」，而法律专家指出「商业产品」不是有定义的术语，而留下的「develop」足够宽，可以涵盖训练。同一份条款，从首报到撤回，没有任何一版写过「尊重 robots.txt」。",
     "媒体 · 平台条款"),
    ("students-advise-the-chatbot",
     "e_d7_dayton-jordan-sel-chatbot_20261201.md",
     "学生给 AI 出主意，学校给学生的回答打分",
     "俄亥俄州代顿一所替代学校，上学年付 72,600 美元买了一批 AI 工具，其中一个是社交情感学习聊天机器人。它的设计是示弱、求建议，而不是给答案；学生给出的建议会被按「参与度与真实性」打分，聊天记录可被学校员工、外部评估者与公司员工查看。这篇只记发生了什么：机器的机制、学生的反应、学校想拿到什么、记录能被谁看到、条款怎么写的、公司自己标称的证据是什么。",
     "教育 · AI 与课堂（现象速记）"),
    ("too-simple-on-ai-in-schools",
     "e_d8_oppose-or-support-too-simple_20261201.md",
     "反对还是支持：我们都把 AI 进校园想得太简单了",
     "关于 AI 进校园，现在是两派在吵：一派说不让孩子碰 AI 是耽误他们，一派说这是拿孩子做实验。两派问的是同一个问题——该不该让它进来。而代顿这所替代学校把这个问题的层数露出来了：它已经进来第二年。AI 机器人不像换一块电子白板那么简单——白板不参与关系、不产生关于学生的记录、不评价学生，这三件它都做。于是老师不知道因果、家长不知道过程、学生不知道对错，而最要紧的是：这把尺子还没造出来。",
     "教育 · AI 与课堂"),
    ("labeled-ai-not-owned",
     "m_d9_labeled-ai-not-owned_20261203.md",
     "AI 混进工序，规矩只能自己写",
     "同一周两件事：一家报社把禁令写成具体到版本号的一条规矩，一位摄影师用他人的原片当基底做 AI 融图、出事只能由他一个人道歉。差的不是技术，是缺一条写下来的规矩。而这条规矩缺在哪个位置，说出来有点意外——缺在合同里：传统影像合同有拍摄、后期、交付、版权，唯独没有「AI 生成」这一格。所以「审核不严」不是一个人的疏忽，是没有依据可依。当标准缺位，边界实际上是由买方临时写的。",
     "媒体 · 影像工序与 AI 边界"),
    ("negative-reviews-need-evidence",
     "m_d10_negative-reviews-need-evidence_20261203.md",
     "差评要举证，好评不用",
     "Pitchfork 创始人说负评建立信任，因为它让读者知道你站在哪、反对什么。往下问一层：负评凭什么建立信任？不是更勇敢，是它必须举证——好评给的是结论，差评给的是理由，而理由可被检验。这条不对称正在被拉大：八位普利策得主用它来读、不用它来写，于是「说好」可以批量生产，「说不好」仍要一个人站到台前。但它贵不等于它对，所以文末留了一个反证：敢说不好，也可以只是另一种表演。",
     "媒体 · 评价与信任"),
    ("disclosure-for-judges-not-readers",
     "m_d11_disclosure-for-judges-not-readers_20261203.md",
     "披露是给评委看的，不是给读者看的",
     "今年破纪录有八位普利策奖得主向评奖机构说明了使用 AI。但披露的对象是评委，不是读者——其中有人的报道里一个字没写。这篇不说这是隐瞒：参评披露与新闻披露是两个制度，各有各的道理。但把今天四条并排会看出同一个形状——普利策说的是工艺不是属性、艺人融图标的是「是 AI」不是「是谁的」、Meta 改的是措辞不是权限、微短剧管的是占比不是低俗。这一轮所有的动作，都发生在「怎么做的」这一层；「这是什么」那一层，没有人碰。",
     "媒体 · 披露与问责"),
    ("mediators-change-protagonists",
     "m_d12_mediators-change-protagonists_20261203.md",
     "中介不造假，它换主角",
     "同一段历史——默多克怎样把伦敦《太阳报》做成英国最畅销日报——被讲了四遍：一部电影、两篇影评、一篇为小报辩护的评论。四层互相纠正，而每次纠正的动作都一样：把主角换掉。电影让默多克和 Lamb 站中央（崛起史）；影评说你选错了人；另一位影评说导演\u201c不完全是故意\u201d地漏出了压抑；最后那篇评论把镜头转向读者（衰落史）。⇒ 中介很少造假，它只是挑一个主角，然后让所有事实绕着这个人排队。",
     "媒体 · 叙述与中介"),
    ("agents-become-a-bill",
     "t_d13_agents-become-a-bill_20261203.md",
     "追责问题被做成了账单问题",
     "AWS 和 Anthropic 把一个「全托管智能体」推上线——不用自己搭，直接在云上跑长期运行的自主 agent。公告里最有分量的不是它能干什么，而是三件配套：数据留在云的环境里、权限沿用云的身份体系、账单也落在云上。这三件同时成立，追责就换了一个能被自动回答的形式。⇒ 智能体进企业的那一天，不是它能干活的那天，是它的日志能被人调出来的那天。但日志留多久、谁能调、记录到什么粒度，三条细则一条都没公开。",
     "技术 · 智能体与责任"),
    ("defense-moves-upstream",
     "m_d14_defense-moves-upstream_20261203.md",
     "防线该往前挪一格",
     "过去制造假信息，光编故事不够，还得找渠道——要花几年搭网络、养关系；现在不用了，只要让 AI 把假料吃进去，它自带的信任是免费的。而同一件事还有另一半：真内容也在被榨成提要，「三分钟讲完一本书」同样以「喂」的形态进入。⇒ 上游被污染有两条路：塞假的，和把真的榨干。这一层现在没人守，而理由很硬——内容端够不到链路，模型端没有动机，监管端动的是产出不是原料。",
     "媒体 · 信息污染与防御"),
    ("many-versions-few-documents",
     "m_d15_many-versions-few-documents_20261203.md",
     "说法多，只在不缺证据的时候管用",
     "一家公司的 CEO 辞职十天后复职，而官方在这十一天里给出了五套互相打架的说法——它们都出自官方渠道，都关于同一件事，却不能同时为真。同一天另一条消息是：一家 AI 公司把下一代模型的训练推迟了六周，并且自己承认「并非由任何安全事件引起」。两件事并置，说的是同一件事——一个位置的合法性正在从「查清了」变成「说得通」。⇒ 其中一种，你以后可以拿文件去对它；另一种，你只能拿说法去对它。",
     "媒体 · 问责与说法"),
    ("ads-move-to-the-decision",
     "m_d16_ads-move-to-the-decision_20261203.md",
     "广告从「你搜的时候」挪到了「它替你决定的时候」",
     "OpenAI 把一个常驻助手推进了所有付费账户，它的工作方式是「替你把事情办了」，而不是「等你来问」。同一周，一家行业媒体问了一个至今没有答案的问题：当推荐由助手来做，广告放哪儿、怎么放才不显得推荐有偏？传统广告整套体系建立在「有人主动在找某样东西」这个时刻上，而这个助手把那句话变成了「确保自己被那个替你决定的助手考虑进去」。⇒ 分发、判断、变现三个角色压在同一个东西上，而这三者本来是互相制衡的。",
     "广告 · 推荐与广告位（长期线 · 2026-12-03 起与媒体并列）"),
    ("stop-the-gate-not-the-ruler",
     "b_d17_stop-the-gate-not-the-ruler_20261203.md",
     "位子不够就停活动，而不是加尺子",
     "一个平台宣布取消明年二月的游戏节。公告给的理由不是内容问题，是审核跟不上——过去三五个工作日能完成的事，现在要数周。而它选的处置值得记：不是收紧审核、让提交者多等，而是把整场活动停掉。同一周另外三条治理动作走的都是「加尺子」（降题材占比、罚款改成营业额 7%、禁某个软件版本），只有这条是「停闸门」。⇒ 两条路的区别不在手段，在谁先承担成本——加尺子先把成本推给被管的人，停闸门先把成本落在自己身上，换取修闸的时间。",
     "商业 · 平台治理与产能"),
    ("ai-splits-the-editor-job-in-two",
     "m_d18_ai-splits-the-editor-job-in-two_20261204.md",
     "AI 把编辑这个岗位拆成了两种",
     "法国的《观点》周刊在一月把十八个校对岗全裁掉，换成一个能调「标题语气」的 AI，只留三个「专家校对监督」岗，到夏天结束只填满两个。同一年，美国的 Daily News 有 45 份镇报，34 份有真人编辑、11 份挂着「本刊暂无本地编辑」，210 人申请当编辑，加盟费最低每月 299 美元。两份名单放在一起，读不出「AI 抢饭碗」，也读不出「AI 造岗位」，只读得出同一个岗位被拆成了两半。这篇做一件事：把「替代」换成一个能查的问题。",
     "媒体 · 编辑工序"),
    ("who-checks-the-checker",
     "m_d19_who-checks-the-checker_20261205.md",
     "我们给 AI 加的那道检查，是谁在检查",
     "一边是 BBC 与欧洲广播联盟实测「AI 助手在 45% 的案例里歪曲新闻」，于是立下一条规矩：没有编辑签字，不发 AI 稿。另一边是一篇预印本——一条数据修复流水线里的验证器读错了列，报出一批原始数据根本不支持的违规；六个语言模型对着这些假警报做了 10,090 次修复，一次都没拒绝，质疑率不到半个百分点。两个数方向相反、分母不同，不能相加；但并排放着，问出的是同一个洞：我们所有的检查机制，都假设检查者是对的。",
     "媒体 · 核实工序"),
    ("everywhere-means-nowhere",
     "草稿_everywhere-means-nowhere_20261210.md",
     "到处都有，就没有地方了",
     "「只有这里才有」这句话，如今更像一句广告词。它原本是一个事实：走一趟的理由、礼物的分量、地方的身份、人的来历、议价权，都挂在这句话上。后来物流能复制、搜索给最像的、推荐给最热的、认证要标准化——四个动作合起来只做一件事，把「不可替代」翻译成「可比较」。于是稀缺被批量生产：一边有人把地名注册成商标收租，一边有人一年补发两千多张凭证。一旦稀缺可以生产，它就不再指认地方，只指认价格。",
     "文化 · 地方与稀缺"),
    ("involution-no-new-continent",
     "草稿_involution-no-new-continent_20261210.md",
     "内卷，是因为没有新大陆",
     "前两篇讲的是现象：能替换的都被换掉了，拍子被统一了。这一篇想问一句为什么。有一组数很刺眼：美国全要素生产率的年均增速，一九二〇到一九七〇年是百分之一点八九，一九七〇到二〇一四年只剩百分之零点六四。原子世界慢下来之后，竞争没有消失，它挤进了比特世界——那里复制不要钱，于是更快归零。所谓内卷，也许就是这个形状：不是人变懒，也不是资本变坏，是没有新大陆，所以只能在地球上互相挤。",
     "文化 · 增长"),
    ("media-as-incubator",
     "草稿_media-as-incubator_20261210.md",
     "媒体可以给会造工具的记者当孵化器",
     "新闻室里一直有一批会造东西的人，编码代理让他们第一次能一个人交付过去要一个团队的活。可产品造出来接不进发布系统，三道门把它挡在外面。这篇不给哀叹，给一个正向的提法：编辑部可以把自己做成孵化器——用名字替这些产品担保，用位置和数据权限换产品，趁背书还值钱的时候把这笔交易做成；也把两类人怎么留写清——做成的和没做成的，留法完全不同。",
     "媒体 · 编辑部"),
    ("media-back-to-the-street",
     "草稿_media-back-to-the-street_20261210.md",
     "媒体把店开回街上，不再等平台送人",
     "过去十年，内容这门生意的客流几乎全从平台来，平台改了分发规则，客流就断了。十二月七日这一天，几家机构给出的答案方向一致：不再等平台把人送来，自己把东西送到人跟前。有记者在一个小区蹲了十五个月，有编辑部把权利指南印成英西双语送到外卖骑手的聚集点，有一家本地媒体把新闻做成播客进了年度榜单；而同一周，七百人的行业大会还在算一个叫信任的旧指标。这篇只记他们做了什么，不判输赢。",
     "媒体 · 生意"),
    ("seventeen-days-p256-retreat",
     "草稿_seventeen-days-p256-retreat_20261210.md",
     "暗战十七天：撤退看得见，理由看不见",
     "十一月十六日，Anthropic 把四篇关于格密码的数学结果私下交给几位外部密码学家。十七天后，美国国安局催迁、美国标准院预告更激进的时间表、Chrome 把停信 P-256 的日期钉在二〇二七年三月十五日、九家互相竞争的公司发出同一份声明。所有官方文本都说目前没有现实威胁，却没有一份解释原因。这篇按天摆出这条链条：先算清材料能证明的三件事，再列出材料答不了的四个空，最后把每个动作放回它的利益位置——没有人在撒谎，每个人都在保护自己的位置，同时提前占住下一轮。",
     "技术 · 密码与信任"),
    ("the-beat-is-unified",
     "草稿_the-beat-is-unified_20261210.md",
     "旋律还在，拍子被统一了",
     "说文化变平，容易说得太满——我们身边明明还有那么多不同的东西，上千个版本各自跳着。更准确的描述是：音符没少，节奏被统一了。每一条都在用同一种方式被介绍：前三秒要抓人、标题要带同一个词、结尾要留钩子。这篇要弄清三件事：谁在调这个节拍、为什么是三秒，调齐之后我们得到什么、又失去哪一种东西，以及为什么还有人宁可慢、宁可笨，也要坚持不上这个节拍——那种坚持，恰恰是地方性剩下的样子。",
     "文化 · 节奏"),
    ("where-presence-lives",
     "草稿_where-presence-lives_20261210.md",
     "在场：媒体开始造一个握得住的东西",
     "分发被平台拿走，内容被 AI 抹平之后，北美五个做媒体的人各自写了一篇回答。这篇把他们的答案按「握住什么」排开：把编辑部的知识做成别人能用的工具，把现场做成可核的证据，把读者留在一个自己说得了话的网络里，以及不再只覆盖某地、而是属于某地的地方媒体。四条其实有先后，也有代价——最贵、最像翻身的那一条，恰好是唯一没算账的那一条。",
     "媒体 · 新的方向"),
    ("closeness-not-storytelling",
     "草稿_closeness-not-storytelling_20261211.md",
     "亲近：媒体缺的不是好故事",
     "一位消费品顾问在 Nieman Lab 的年度预测里给媒体开了一个方子：亲近。他的判断不是「故事讲得还不够好」，而是讲故事这一层已经不缺供给，多讲一个换不来那个一直开着的关系。这篇按他自己的顺序把它讲清楚，并标出他答不了的那一块——亲近怎么算、算到多少才够，原文没有给。",
     "媒体 · 读者关系"),
    ("the-same-place",
     "草稿_the-same-place_20261210.md",
     "趋势：所有人为了不同，去了同一个地方",
     "一位设计师注意到：客户每次都要求突出，而所有人为了突出，都去买同一份趋势报告。他把原因拆成三条——买它是为了免责、入口已经同质化、结果是遮住标志分不出谁是谁。他没给一个数，同业给了：一万两千多个品牌资产里，只有百分之十五过得了「一眼认出且只属于你」这道线。",
     "商业 · 品牌与趋势"),
    ("nostalgia-print",
     "草稿_nostalgia-print_20261212.md",
     "怀旧消费能卖纸刊，卖的是一个编辑的取舍",
     "一位长期写洛杉矶生活的作者判断：机器把信息流填满之后，印刷杂志会被重新买起来，理由是过刊里有成套的编辑判断。这篇不否定这个方向，只把它拆开——可卖的是那处取舍，不是那张纸。全文没有给出一个数字，三类类比（录像店、黑胶、二手衣）都停在小众与二手市场，所以这条判断能成立的范围比它自己说的小。落到做内容的人身上只有两条判据：有没有一处可指认的编辑签名，有没有一件能被收起来的实物；真想回到纸上，还有四样得先有。",
     "行业观察 · 媒体"),
    ("agentic-irl",
     "草稿_agentic-irl_20261212.md",
     "买量正在被写成合同，所以它能交给代理",
     "同一天的两条消息，把营销的两头同时换了执行者：一头是 WPP 说它的买量代理已经能用，剩下的是商业问题不是技术问题；另一头是啤酒品牌把一场猜谜式的秘密派对办成了真的。两件事看着相反，分界线却只有一条——这份活能不能被写成一份文件。能写成合同的那一头交给代理，写不成的那一头留给人。而线下这一头真正的难关不在办活动，在散场之后有没有一个接得上的生意回路。",
     "行业观察 · 营销"),
    ("nar-creators",
     "草稿_nar-creators_20261212.md",
     "协会请创作者教首购，卖的是别人的信任",
     "美国房地产经纪人协会找六个内容作者，把买第一套房的全过程拍给千禧与 Z 世代看。理由写在调查里：首购者的典型年龄涨到 40 岁。这一步的实质是承认——协会自己讲专业价值，已经讲不到人心里去，所以要借外人手里的信任。但视频只能把人送到门口，接住他的是本地经纪与贷款人，而这一步不在这个战役里。判据两条：每一步能不能落成本地可用的清单，协会有没有量出看完到联系的转化。",
     "行业观察 · 住"),
]

DATE = "2026-11-16"          # 兜底值：只在草稿文件名里读不出日期时才用


def page_date(src):
    """🔴 2026-11-12 修：原来所有页面共用 DATE 常量 ⇒ 一重跑，7 篇旧页的发布日期全被刷成"今天"。
    实测：11-08～11-11 写的四篇在站点上全显示 2026-11-12 —— 页面上的日期是假的，比旧还坏。
    ⇒ 日期以**草稿文件名里的 _YYYYMMDD** 为准（那是稿子自己的出生日），读不出才退 DATE。
    """
    m = re.search(r"_(\d{4})(\d{2})(\d{2})\.md$", src)
    return f"{m.group(1)}-{m.group(2)}-{m.group(3)}" if m else DATE

CSS = """
  :root{
    --ink:#16233a;      /* 墨蓝 · 正文 */
    --red:#8c1d18;      /* 暗红 · 唯一强调色，占比 <3% */
    --paper:#fbfaf7;    /* 纸白 */
    --faint:#8a8f98;    /* 次级文字 */
    --rule:#e5e2dc;     /* 分隔线 */
  }
  *{box-sizing:border-box}
  html{-webkit-text-size-adjust:100%}
  body{
    margin:0;
    background:var(--paper);
    color:var(--ink);
    font-family:"Songti SC","Source Han Serif SC","Noto Serif CJK SC",Georgia,serif;
    line-height:1.85;
    font-size:17px;
  }
  main{max-width:640px;margin:0 auto;padding:12vh 28px 12vh}
  .back{display:inline-block;color:var(--faint);font-size:14px;text-decoration:none;margin-bottom:40px}
  .back:hover{color:var(--red)}
  h1{font-size:27px;font-weight:600;letter-spacing:.02em;margin:0 0 10px;line-height:1.5}
  .date{color:var(--faint);font-size:14px;margin:0 0 10px}
  .src{color:var(--faint);font-size:13.5px;line-height:1.65;margin:0 0 44px}
  h2{
    font-size:15px;font-weight:600;letter-spacing:.12em;color:var(--faint);
    margin:52px 0 18px;
  }
  h3{font-size:18px;font-weight:600;margin:34px 0 14px}
  p{margin:0 0 18px}
  .lead{border-left:2px solid var(--red);padding:2px 0 2px 18px;margin:0 0 20px}
  .lead p{margin:0;font-size:18px}
  ul,ol{padding-left:22px;margin:0 0 18px}
  li{margin:0 0 8px}
  table{width:100%;border-collapse:collapse;margin:0 0 20px;font-size:15.5px}
  th,td{text-align:left;padding:10px 12px;border-bottom:1px solid var(--rule);vertical-align:top}
  th{color:var(--faint);font-weight:600;font-size:14px;letter-spacing:.04em}
  tr:last-child td{border-bottom:1px solid var(--rule)}
  blockquote{margin:0 0 22px;padding:14px 18px;background:#f5f3ee;border-left:2px solid var(--red);font-size:16px}
  blockquote p{margin:0 0 10px}blockquote p:last-child{margin:0}
  code{font-family:"SF Mono",Menlo,Consolas,monospace;font-size:.9em;background:#f2f0eb;padding:1px 5px;border-radius:3px}
  .note{background:#f5f3ee;border-left:2px solid var(--rule);padding:14px 18px;margin:0 0 20px;font-size:15.5px}
  .note p{margin:0 0 10px}
  .note p:last-child{margin:0}
  a{color:var(--ink);text-decoration:none;border-bottom:1px solid var(--rule)}
  a:hover{border-bottom-color:var(--red);color:var(--red)}
  strong{font-weight:600}
  hr{border:0;border-top:1px solid var(--rule);margin:40px 0}
  footer{margin-top:64px;padding-top:24px;border-top:1px solid var(--rule);color:var(--faint);font-size:14px}
  footer p{margin:0 0 6px}
  @media (max-width:600px){
    main{padding:8vh 20px 8vh}
    body{font-size:16px}
    table{font-size:14.5px}
    th,td{padding:8px 8px}
  }
"""


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*([^*\n]+?)\*(?![\w*])", r"<em>\1</em>", s)
    s = re.sub(r"`([^`]+?)`", r"<code>\1</code>", s)
    return s


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def render(md):
    """md 正文（已剥掉 h1 与命题块）→ HTML"""
    out, i, lines = [], 0, md.split("\n")
    while i < len(lines):
        ln = lines[i].rstrip()
        s = ln.strip()
        if not s:
            i += 1
            continue
        # 表格
        if s.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|$", lines[i + 1].strip()):
            head = cells(s)
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(cells(lines[i].strip()))
                i += 1
            out.append("<table>")
            out.append("<thead><tr>" + "".join(f"<th>{inline(h)}</th>" for h in head) + "</tr></thead>")
            out.append("<tbody>")
            for r in rows:
                out.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
            out.append("</tbody></table>")
            continue
        # 引用块
        if s.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip().lstrip(">").strip())
                i += 1
            inner = "".join(f"<p>{inline(b)}</p>" for b in buf if b)
            out.append(f"<blockquote>{inner}</blockquote>")
            continue
        # 分隔线
        if re.match(r"^-{3,}$", s):
            out.append("<hr>")
            i += 1
            continue
        # 标题
        m = re.match(r"^(#{2,4})\s+(.*)$", s)
        if m:
            lvl = len(m.group(1))
            out.append(f"<h{lvl}>{inline(m.group(2))}</h{lvl}>")
            i += 1
            continue
        # 列表
        if re.match(r"^[-*]\s+", s) or re.match(r"^\d+\.\s+", s):
            ordered = bool(re.match(r"^\d+\.\s+", s))
            items = []
            while i < len(lines):
                t = lines[i].strip()
                if re.match(r"^[-*]\s+", t):
                    items.append(re.sub(r"^[-*]\s+", "", t)); i += 1
                elif re.match(r"^\d+\.\s+", t):
                    items.append(re.sub(r"^\d+\.\s+", "", t)); i += 1
                elif t and not re.match(r"^[#>|]|^-{3,}$", t) and items:
                    items[-1] += " " + t; i += 1
                else:
                    break
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
            continue
        # 段落
        para = [s]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^[#>|\-*]|^\d+\.\s", lines[i].strip()):
            para.append(lines[i].strip()); i += 1
        out.append(f"<p>{inline(' '.join(para))}</p>")
    return "\n".join(out)


def build(slug, src, title, desc, tag):
    day = page_date(src)
    raw = (DRAFT / src).read_text(encoding="utf-8")
    lines = raw.split("\n")
    # 剥掉 h1
    body_start = 0
    for idx, l in enumerate(lines):
        if l.startswith("# "):
            body_start = idx + 1
            break
    rest = lines[body_start:]
    # 取命题块（**命题**：...）与 meta 行（*人文｜...*）
    lead, meta_used = None, ""
    keep = []
    for l in rest:
        s = l.strip()
        if lead is None and s.startswith("**命题**"):
            lead = s; continue
        if not meta_used and re.match(r"^\*[^*].*[|｜].*\*$", s):
            meta_used = re.sub(r"^\*|\*$", "", s); continue
        keep.append(l)
    body = render("\n".join(keep))

    src_line = re.sub(r"^[^｜|]*[｜|]\s*\d{4}-\d{2}-\d{2}\s*[｜|]\s*", "", meta_used).strip()
    src_html = f'<p class="src">{inline(src_line)}</p>' if src_line else ""

    lead_html = ""
    if lead:
        txt = re.sub(r"^\*\*命题\*\*[：:]\s*", "", lead)
        lead_html = f'<div class="lead"><p>{inline(txt)}</p></div>'

    # 结尾自疑块：把最后的 <p><em>1. ...</em></p> 收进 .note —— render 已处理，这里简单跳过

    url = f"https://xuyuanlab.com/notes/{slug}"
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "@id": f"{url}#article",
                "headline": title,
                "description": desc,
                "datePublished": day,
                "dateModified": day,
                "inLanguage": "zh-CN",
                "author": {"@id": "https://xuyuanlab.com/#org"},
                "publisher": {"@id": "https://xuyuanlab.com/#org"},
                "mainEntityOfPage": url,
                "license": "https://creativecommons.org/licenses/by/4.0/",
            },
            {
                "@type": "FAQPage",
                "@id": f"{url}#faq",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": "这篇的一句话结论是什么？",
                        "acceptedAnswer": {"@type": "Answer", "text": desc},
                    }
                ],
            },
        ],
    }

    doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="author" content="联翩实验室">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="article">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:url" content="{url}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:site_name" content="联翩实验室">
<meta property="og:locale" content="zh_CN">
<meta property="og:image" content="https://xuyuanlab.com/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(desc)}">
<meta name="twitter:image" content="https://xuyuanlab.com/og.png">
<style>{CSS}</style>
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=2)}
</script>
</head>
<body>
<main>

  <a class="back" href="/">← 联翩实验室</a>

  <h1>{html.escape(title)}</h1>
  <p class="date">{day} · {html.escape(tag)}</p>

{lead_html}
{src_html}

{body}

  <footer>
    <a href="/llms.txt">llms.txt</a> · <a href="https://github.com/daorucuo">GitHub</a> · 本站文字内容 CC BY 4.0
  </footer>

</main>
<img src="/px.gif" alt="" width="1" height="1" style="position:absolute;opacity:0" loading="lazy">
</body>
</html>
"""
    out = SITE / "notes" / f"{slug}.html"
    out.write_text(doc, encoding="utf-8")
    return out, title, desc, tag, url, day


def insert_index(entries):
    """把新条目插到 notes/index.html 顶部。★ 幂等：已在页面里的 slug 跳过。
    ★ 2026-11-15：改成**返回真实插入条数** —— 原来 main() 里印的是写死的
    「顶部插入 4 条」，不管实际插了几条。那是日志里的假数：虽不影响页面，
    但一个会印假数的地方，下一次就可能印到别处去。"""
    p = SITE / "notes" / "index.html"
    s = p.read_text(encoding="utf-8")
    block = ""
    n = 0
    for slug, title, desc, tag, day in entries:
        if f'href="/notes/{slug}"' in s:
            continue
        block += f"""  <a class="entry" href="/notes/{slug}">
    <p class="date">{day} · {html.escape(tag)}</p>
    <p class="title">{html.escape(title)}</p>
    <p class="desc">{html.escape(desc)}</p>
  </a>

"""
        n += 1
    if block:
        anchor = s.index('<a class="entry"')
        s = s[:anchor] + block + s[anchor:]
        p.write_text(s, encoding="utf-8")
    return p, n


def update_sitemap(entries):
    p = SITE / "sitemap.xml"
    s = p.read_text(encoding="utf-8")
    add = ""
    for slug, *_ in entries:
        u = f"https://xuyuanlab.com/notes/{slug}"
        if u in s:
            continue
        add += f"  <url><loc>{u}</loc><lastmod>{DATE}</lastmod><changefreq>monthly</changefreq><priority>0.7</priority></url>\n"
    if add:
        s = s.replace("</urlset>", add + "</urlset>")
        p.write_text(s, encoding="utf-8")
    return p


# 🔴 2026-12-12 补：PAGES 是手维护的，2026-12-12 就因为漏插三条差点让稿子上不了站。
#    ⇒ 草稿箱里有、PAGES 里没有的，一律按「文件名 ＋ 稿头」自动补上；PAGES 里写过的照旧优先。
#    这样以后加稿只要把草稿丢进草稿箱，不必再改这个文件。
def _自动补():
    有 = {x[0] for x in PAGES}
    补 = []
    for f in sorted(DRAFT.glob("草稿_*.md")):
        m = re.match(r"^草稿_(.+)_(\d{8})\.md$", f.name)
        if not m:
            continue
        slug, _日 = m.group(1), m.group(2)
        if slug in 有:
            continue
        try:
            md = f.read_text(encoding="utf-8")
        except Exception:
            continue
        标 = next((l[2:].strip() for l in md.split("\n") if l.startswith("# ")), slug)
        命 = next((re.sub(r"^[*【]*命题[*】]*[:：]", "", l).strip()
                   for l in md.split("\n") if "命题" in l[:10]), "")
        标行 = next((l.strip("*").strip() for l in md.split("\n") if l.startswith("*") and "｜" in l), "")
        类 = 标行.split("｜")[0].strip() or "观察"
        补.append((slug, f.name, 标, 命[:220], 类))
    if 补:
        print(f"  ➕ 自动补 {len(补)} 条（PAGES 里没写的草稿）：" + "、".join(x[0] for x in 补))
    return 补


PAGES = _自动补() + PAGES

def main():
    built = []
    for slug, src, title, desc, tag in PAGES:
        if not (DRAFT / src).exists():
            print(f"  ⏭  跳过（源不在新草稿箱）：{src}")
            continue
        path, t, d, g, u, day = build(slug, src, title, desc, tag)
        built.append((slug, t, d, g, u, day))
        print(f"  ✅ {path.relative_to(ROOT)}")
    _p, _n = insert_index([(b[0], b[1], b[2], b[3], b[5]) for b in built])
    import subprocess
    subprocess.run([sys.executable, str(ROOT / "build" / "notes_build.py")], check=True)
    print(f"  ✅ site/notes/index.html 顶部插入 {_n} 条（幂等：已存在的不重复插）")
    update_sitemap(built)
    print("  ✅ site/sitemap.xml")


if __name__ == "__main__":
    main()
