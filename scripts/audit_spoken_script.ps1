<#
  audit_spoken_script.ps1 — 短视频口播稿通用自检脚本
  用途：在文案定稿前，机械核查"形"层面的问题（重复、层级、长度、禁词、回扣）。
        "义"层面的判断（逻辑是否通顺、价值句是否被误删）仍需人工过一遍。

  用法：
    powershell -ExecutionPolicy Bypass -File audit_spoken_script.ps1 -Path "D:\...\口播正文.md"
    powershell -ExecutionPolicy Bypass -File audit_spoken_script.ps1 -Path "..." -Save
    powershell -ExecutionPolicy Bypass -File audit_spoken_script.ps1 -Path "..." -TopN 15

  背景：源自第 62 集（2026-11-29）的 11 轮文案讨论，把创作者反复指出的
        "念出来冗余 / 逻辑跳 / 术语没定义"等问题转成可量化检查项。
  配套根因库：E:\BaiduSyncdisk\WorkSpace\社交媒体\文案复盘\口播文案反馈根因分析与检查清单.md
#>

param(
  [Parameter(Mandatory = $true)][string]$Path,
  [switch]$Save,
  [int]$TopN = 12,
  [int]$MaxClause = 22,
  [int]$MinParaSent = 2,
  [int]$MaxParaSent = 4,
  [int]$RepeatWindowSec = 30,
  [int]$CharsPerMin = 240
)

$ErrorActionPreference = 'Stop'
$out = New-Object System.Collections.Generic.List[string]
function W([string]$s) { $out.Add($s) }

if (-not (Test-Path -LiteralPath $Path)) { throw "文件不存在: $Path" }
$raw = [System.IO.File]::ReadAllText($Path, [System.Text.Encoding]::UTF8)

# ---------- 正文提取：若有 "## 口播文案" 标题则只取该节，否则全文 ----------
$body = $raw
$m = [regex]::Match($raw, '(?m)^##\s*口播文案\s*$')
if ($m.Success) {
  $rest = $raw.Substring($m.Index + $m.Length)
  $n = [regex]::Match($rest, '(?m)^##\s')
  $body = if ($n.Success) { $rest.Substring(0, $n.Index) } else { $rest }
}
$body = $body.Trim()

# ---------- 受保护原话（必留、不得改动）——其内部的括号与超长分句不计为违规 ----------
$protected = @(
  '请阅读以下智能体文件夹中的文档，为我解读该智能体有哪些职责；每项职责要求的输入与输出分别是什么：（后面带上智能体文件夹的绝对路径）',
  '如果我要你履行某某职责，我该如何向你提问？需要提供什么信息？'
)
$bodyNoProtected = $body
foreach ($p in $protected) { $bodyNoProtected = $bodyNoProtected.Replace($p, '') }

# ---------- 工具函数 ----------
function Mask-Quotes([string]$s) {
  $sb = New-Object System.Text.StringBuilder; $inQ = $false
  foreach ($ch in $s.ToCharArray()) {
    if ($ch -eq [char]0x201C) { $inQ = $true; [void]$sb.Append($ch); continue }
    if ($ch -eq [char]0x201D) { $inQ = $false; [void]$sb.Append($ch); continue }
    if ($inQ -and ($ch -eq [char]0x3002 -or $ch -eq [char]0xFF01 -or $ch -eq [char]0xFF1F)) { [void]$sb.Append([char]0x0001) }
    else { [void]$sb.Append($ch) }
  }
  $sb.ToString()
}
function Han([string]$s) { return [regex]::Matches($s, '[\u4e00-\u9fff]').Count }
function SentCount([string]$s) { return [regex]::Matches((Mask-Quotes $s), '[。！？]').Count }

W "===== 口播稿自检报告 ====="
W "文件: $Path"
W "生成: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
W ""

$han = Han $body
$secs = [Math]::Round($han / $CharsPerMin * 60)
W "[1] 篇幅"
W "    纯汉字 $han  字 | 约 $([Math]::Round($han/$CharsPerMin,1)) 分钟（$CharsPerMin 字/分）| 约 $secs 秒"
$warnHan = if ($han -lt 600 -or $han -gt 2800) { "  << 超出常规区间 600~2800，请确认本期定位" } else { "" }
W "    $warnHan"
W ""

$paras = [regex]::Split($body, "\r?\n\r?\n") | Where-Object { $_.Trim() -ne '' }
W "[2] 段落分布（每段应为 $MinParaSent ~ $MaxParaSent 句）"
$badPara = @()
$idx = 0
foreach ($p in $paras) {
  $idx++
  $n = SentCount $p
  $mark = if ($n -lt $MinParaSent -or $n -gt $MaxParaSent) { '  << 违规' } else { '' }
  if ($mark) { $badPara += "P$idx ($n 句)" }
  W ("    P{0,-3} {1} 句 {2} 字{3}" -f $idx, $n, (Han $p), $mark)
}
W "    段落数 $($paras.Count) | 违规 $(([regex]::Matches(($badPara -join ' '),'P')).Count) 处"
W ""

W "[3] 呼吸：单分句超 $MaxClause 汉字（受保护原话内部不计）"
$clauses = $bodyNoProtected -split '[，。？！；、]' | ForEach-Object { $_.Trim() } | Where-Object { $_ -ne '' }
$long = @()
foreach ($c in $clauses) {
  $n = Han $c
  if ($n -gt $MaxClause) { $long += ("    $n 字 | $c") }
}
W "    超长分句 $($long.Count) 处"
foreach ($l in $long) { W $l }
W ""

W "[4] 复现词（相邻 $RepeatWindowSec 秒内同一实名词反复出现 = 冗余候选，根因 R1）"
$stop = @('就是','这个','那个','可以','什么','怎么','所以','因为','而且','一下','一个','我们','他们','自己','这些','那些','真的','非常','其实','已经','还有','一样','如果','不过','然后','或者','它们','不会','不是','都是','这样','那样','知道','看到','现在','之前','之后','当时','其中','于是','并且','没有','东西','事情','时候','地方','问题','方面','部分','方式','结果','原因','内容','的话','的话')
# 中文无词边界：先按非汉字切成"汉字连续段"，再对每段枚举全部 2~5 字子串计数
$freq = @{}
foreach ($run in [regex]::Matches($body, '[\u4e00-\u9fff]+')) {
  $s = $run.Value
  for ($i = 0; $i -lt $s.Length; $i++) {
    for ($L = 2; $L -le 5; $L++) {
      if ($i + $L -le $s.Length) {
        $w = $s.Substring($i, $L)
        if ($stop -contains $w) { continue }
        if ($freq.ContainsKey($w)) { $freq[$w]++ } else { $freq[$w] = 1 }
      }
    }
  }
}
$cands = $freq.GetEnumerator() | Where-Object { $_.Value -ge 3 } | Sort-Object Value -Descending
$top = @()
foreach ($t in $cands) {
  # 包含关系过滤：若 A 是更长且次数不小的 B 的子串，A 视为碎片丢弃
  $isFragment = $false
  foreach ($u in $cands) {
    if ($u.Key -ne $t.Key -and $u.Key.Length -gt $t.Key.Length -and $u.Key.Contains($t.Key) -and $u.Value -ge $t.Value) { $isFragment = $true; break }
  }
  if (-not $isFragment) { $top += $t }
  if ($top.Count -ge $TopN) { break }
}
if ($top.Count) {
  foreach ($t in $top) {
    $i = $body.IndexOf($t.Key)
    $ctx = ''
    if ($i -ge 0) {
      $st = [Math]::Max(0, $i - 6); $len = [Math]::Min(16, $body.Length - $st)
      $ctx = $body.Substring($st, $len) -replace '\s+', ' '
    }
    $flag = if ($t.Value -ge 4) { '  << 重点排查' } else { '' }
    W ("    {0,-8} x{1}   例: {2}{3}" -f $t.Key, $t.Value, $ctx, $flag)
  }
} else { W "    无复现 >=3 次的候选词" }
W ""

W "[5] 回扣链检查（'刚才说的 / 前面展示的' 等必须能在前文找到实体，根因 R4）"
$cb = @('刚才说的','刚才讲','前面展示的','前面看到的','前面说的','上面讲的','前面提到','刚才提到','前面那')
$cbHits = @()
$idx = 0
foreach ($p in $paras) {
  $idx++
  foreach ($c in $cb) {
    if ($p.Contains($c)) { $cbHits += "    P$idx 命中 '$c' :: $(if($p.Length -gt 60){$p.Substring(0,60)+'…'}else{$p})" }
  }
}
if ($cbHits.Count -eq 0) { W "    无回扣词" } else { foreach ($h in $cbHits) { W $h } }
W ""

W "[6] 禁词与硬约束"
$ban = @('免费无限量','一键全自动','100%','完全不会封号','保证','彻底解决','稳赚','必赚','躺赚','回本',
  '评论区扣1','评论区扣 1','扣个1','扣个 1','私信领取','加微信','进群领取','私信我','私我','加我微信','关注领取','点击领取')
$banHits = @()
foreach ($w in $ban) { if ($body.Contains($w)) { $banHits += $w } }
W "    禁词命中 $($banHits.Count) 处 $(if($banHits){':: ' + ($banHits -join ', ')})"

$hard = @(
  @{n='提问原话一'; t='请阅读以下智能体文件夹中的文档，为我解读该智能体有哪些职责；每项职责要求的输入与输出分别是什么：（后面带上智能体文件夹的绝对路径）'},
  @{n='提问原话二'; t='如果我要你履行某某职责，我该如何向你提问？需要提供什么信息？'},
  @{n='安全比喻·诈骗电话'; t='诈骗电话'},
  @{n='安全比喻·影分身'; t='影分身'},
  @{n='安全比喻·听话符'; t='听话符'},
  @{n='品牌署名'; t='我是 CC，分享我的 AI 应用来时路。'}
)
foreach ($h in $hard) {
  $ok = $body.Contains($h.t)
  W ("    {0,-16} {1}" -f $h.n, $(if ($ok) { '存在' } else { '缺失  << 需确认（本期必留项）' }))
}

# 格式杂质
$md = [regex]::Matches($bodyNoProtected, '(?m)^\s*(#{1,6}\s|\*\*|[-*+]\s|\d+[\.、]\s|>|```)')
$paren = [regex]::Matches($bodyNoProtected, '[\uff08][^\uff09]{0,40}[\uff09]')
$bracket = [regex]::Matches($bodyNoProtected, '\[[^\]]{0,40}\]')
W "    Markdown 杂质 $($md.Count) 处 | 全角括号 $($paren.Count) 处 | 方括号 $($bracket.Count) 处（受保护原话内不计）"
$daily = @('每天','天天','日更','每日','每时','实时','24小时','全天候','每日更新')
$dailyHits = @()
foreach ($w in $daily) { if ($body.Contains($w)) { $dailyHits += $w } }
if ($dailyHits.Count -eq 0) {
  W "    日更/频次断言扫描：无（每天/天天/日更/每日/实时 等 0 处）"
} else {
  W "    日更/频次断言扫描：命中 $($dailyHits.Count) 处 -> $($dailyHits -join ', ')"
  W "      << 此类表述必须有实测依据（归档目录日期分布 / 文件时间戳 / 技能包参数），否则按根因 R11 改为可核验说法"
}
W ""

W "[7] 段落职责标签（粗粒度启发，仅作人工复核提示，非违规判定；根因 R2）"
$tags = [ordered]@{
  '痛点' = '贵|太费时间|发愁|焦虑|买数据'
  '功能' = '智能体|盯|扫|抓|获取'
  '参数' = '关键词簇|门槛|1000 赞|9 个|30 位|--'
  '价值' = '一目了然|值|有用|拆爆款|找选题|复盘|省|白拿'
  '过渡' = '看到这儿|所以今天|接下来|那具体|先来看|接着看|最后看'
  '概念' = '定义文件夹|智能体框架|路人甲|上下文污染|岗位职责'
}
$idx = 0
foreach ($p in $paras) {
  $idx++
  $hit = @()
  foreach ($k in $tags.Keys) { if ($p -match $tags[$k]) { $hit += $k } }
  $flag = if ($hit.Count -gt 2) { '  (标签偏多：人工确认是否混层)' } else { '' }
  W ("    P{0,-3} [{1}]{2}" -f $idx, ($hit -join '/'), $flag)
}
W ""

W ""
W "[8] 平台敏感词扫描（按目标发布平台词库；根因 R12）"
$highRisk = @('抖音','douyin','tiktok','快手','小红书','视频号','B站','抓取','抓数据','爬取','爬虫','采集','查询','抓','扫库','私信领取','加微信','评论区扣')
$softRisk = @('免费','零成本','不要钱','必','最','第一','唯一','绝对','顶级','极致','100%','保证','一定能','回复 XX','链接','扫码','购买')
$hr = @()
foreach ($w in $highRisk) { if ($body.Contains($w)) { $hr += ("$w x" + ([regex]::Matches($body,[regex]::Escape($w))).Count) } }
$sr = @()
foreach ($w in $softRisk) { if ($body.Contains($w)) { $sr += ("$w x" + ([regex]::Matches($body,[regex]::Escape($w))).Count) } }
if ($hr.Count -eq 0) {
  W "    高危词（平台名 / 抓取采集查询类 / 硬导流）：0 命中"
} else {
  W "    高危词命中 $($hr.Count) 项：$($hr -join ', ')"
  W "      << 高危词必须清零。平台名改用代称；抓取/采集/查询类按语境换成 整理/收集/汇总/读取/提取"
}
if ($sr.Count -eq 0) {
  W "    需人工判读词（免费/必/最/第一/绝对…）：0 命中"
} else {
  W "    需人工判读词 $($sr.Count) 项：$($sr -join ', ')"
  W "      << 逐条看语境：极限词清单项要清零；序数步骤（第一步）、技术术语（绝对路径）可保留"
}
W ""
W "===== 机械项已查完；'义'层面（逻辑是否通顺、价值句是否被误删、术语是否自解释）需人工按根因库清单过一遍 ====="
$text = $out -join "`r`n"
Write-Output $text
if ($Save) {
  $report = [System.IO.Path]::ChangeExtension($Path, '.audit.txt')
  [System.IO.File]::WriteAllText($report, $text + "`r`n", (New-Object System.Text.UTF8Encoding($false)))
  Write-Output ""
  Write-Output "报告已保存: $report"
}
