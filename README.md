# 东周列国-春秋（BC636）

<img src="preview.jpg" alt="东周列国-春秋（BC636）封面" width="220" align="right">

前636年冬，周襄王出居郑国，王子带据温。秦、晋都有机会奉王还都。扮演国君时，你得说服国内卿族出兵。扮演卿大夫时，你也可以自己呈案、游说，或为故国举兵。

**剧本、卿族政治和局势现已合成一个子模组。** 原名《春秋列国志》。一次构建即可得到 `cq_zhouxia`，无需下载三个旧仓库。支持 CK3 1.21.2，使用简体中文。

[开局与玩法](#前636年冬怎么玩) · [史料与推拟](#史料与推拟) · [Steam 工坊页面](https://steamcommunity.com/sharedfiles/filedetails/?id=3865598624)

<br clear="right">

## 安装

### 使用工坊母版

1. 安装 CK3 和 [《大梦春秋III》](https://steamcommunity.com/sharedfiles/filedetails/?id=3828404105) 1.21.2.1。
2. [下载本仓库](https://github.com/organization-chunqiu-for-ck3/Chunqiu/archive/refs/heads/main.zip)并解压。在含有 `build.py` 的目录打开终端，使用 Python 3.10 或更高版本运行下列命令。只需标准库。

```powershell
python -B build.py
```

3. 退出游戏和启动器。将 `dist/mod/` 下的 **`cq_zhouxia` 文件夹**和 **`cq_zhouxia.mod`** 一起复制到文档目录下的 `Paradox Interactive/Crusader Kings III/mod/`。已有同名开发版时请先备份并移出旧版，避免残留文件。
4. 在播放集中依次启用《大梦春秋III》和《东周列国-春秋（BC636）》。关闭旧版三个分模组、同名工坊副本和独立 [Fix](https://github.com/organization-chunqiu-for-ck3/Chunqiu-fix)。保留原播放集以读取旧档，整合版建议新开一局。

如果自动查找失败，用实际路径指定两个目录。

```powershell
python -B build.py --parent "E:/Steam/steamapps/workshop/content/1158310/3828404105" --game "E:/Steam/steamapps/common/Crusader Kings III/game"
```

### 使用 Git 母版

如已在使用 [dmcq 的 3572173 版本](https://github.com/MrWen2005/dmcq/tree/3572173d471cf4b3071ef15a1e20a9d880726a68)，可用下列命令。把示例目录换成本地母版目录。构建时仍需安装工坊母版，以便复原剧本沿用的路网、疫病和两份省份历史。

```powershell
python -B build.py --git-parent "E:/mods/dmcq" --out dist/git/mod
```

从 `dist/git/mod/` 复制同名文件夹与描述符。游戏中只启用 Git 母版和带「Git 适配」字样的本模组。两种构建共用安装目录，每次选一种。

这一适配版在「公卿议政」概览加入了王职和天下舆图入口。周天子可任免左右卿士，卿士与本国执政卿分开。前636年冬不预组荆楚和汉阳诸姬两大军盟，随仍向楚纳贡。举兵复国时可查看[预计联军兵力](git-parent/src/common/script_values/cq_rf_forecast.txt)，其他故国也能响应。

## 前636年冬怎么玩

在「王出居郑」「泓水余波」「东方诸侯」「卿族当国」四篇中选一位人物，或从「任意统治者」入局。保留「共议军国」规则。前770年开局沿用母版卿议和局势，即使推进到前636年也不会切换。两开局共用汉地地图。

- **公卿议政**　按 **Alt+F1** 打开议政窗口。国君点「下诏征案」，七日内在「议场」排案。发兵、任卿、封邑各占一席，封赏和收邑共用一席。每案依次陈议、折冲、收票，各七日。按各家家势计票，国君逐案裁决，散朝后可查总单。
- **用兵和复国**　朝贡战先由公室出战，可议召卿族。征服战直接动员双方有资格参战的本国卿族。开局有 28 个故国的 47 家新附卿族，家势按三成计。请求接纳获准能恢复在本朝的家势，仍可保有故国宣称。
- **奉周和纳贡**　独立诸侯奉周后仍自掌财赋和兵役。成为直属封臣后按契约履行义务。随向楚、萧向宋、须句与颛臾向鲁、滑向卫纳贡，五国各有朝议。
- **华夷之辨与礼乐征伐**　用「观天下之势」查看诸夏身份、会席、王室权威和天下秩序。霸主救援与国内朝议、军书和战后贡献结算相连。

## 史料与推拟

[人物与亲缘表](reference/households.csv)中的 `grade`、`source`、`named_by`、`kin_source` 区分史载、推定和拟制。可对照[史料索引](reference/sources.psv)、[周室与主要公室](reference/cq_bridge_core.psv)、[其他公室](reference/cq_bridge_other.psv)及[卿族谱系](reference/cq_bridge_ministers.psv)。

前636年冬共复核 1,882 县，调整 206 县归属。参见[改隶方案](reference/cq_636_domains.psv)、[逐国复核](reference/cq_636_domains_review.psv)和[疆域依据](reference/cq_636_domains_refs.psv)。资料表供查证，单独编辑表格不会改写游戏脚本。

## 构建与校验

[共用源码](src)和[差量清单](module.json)生成工坊母版适用的 1,070 个文件。Git 适配只替换或新增 46 个输出，见[适配源码](git-parent/src)和[清单](git-parent/overrides.json)，共 1,084 个文件。每次构建另生成一个便携式启动器描述符。构建器会去除上游文本的 UTF-8 BOM 并统一换行后校验，按字符区间复原差量，再逐文件核对输出。

| 操作 | 命令 |
| --- | --- |
| 在内存中校验工坊母版构建 | `python -B build.py --check` |
| 校验 Git 适配版 | `python -B build.py --git-parent "E:/mods/dmcq" --check` |
| 试改已有源码，保留上游校验 | `python -B build.py --dev --out dist/test` |
| 无需游戏文件的源码检查 | `python -B -m unittest test_build` |

提示上游文件不匹配时，请核对母版版本和目录。已有不同内容的输出目录不会被覆盖，可用 `--out` 指向新目录。

原分仓的提交历史保留在本仓库中。[前636年冬](https://github.com/organization-chunqiu-for-ck3/Chunqiu-Scenario/tree/972f147e29490dc2c6c5234289fe985f3debbde1)、[卿族政治](https://github.com/organization-chunqiu-for-ck3/Chunqiu-Politics/tree/a6cf7dfc3614fec54d0203caeb9d5e68edcbd59d)和[局势](https://github.com/organization-chunqiu-for-ck3/Chunqiu-Situations/tree/08f2647e10f665600accde90d65ec1335e25c52d)链接指向合并前的快照。

感谢《大梦春秋III》制作组。本项目是玩家制作的子模组。
