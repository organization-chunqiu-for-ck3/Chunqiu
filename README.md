# 春秋列国志 · 前636年冬

前636年冬，王子带据温，周襄王出居郑国。勤王的使者即将西行，秦、晋都想争取这次机会。

本仓库提供前636年冬的共同剧本。包含地图范围、列国疆域和世系、开局正统性、官爵与城邑配置，以及周王出奔、秦晋勤王和还都请赏等事件。可从「王出居郑」「泓水余波」「东方诸侯」「卿族当国」四组选人页进入，共十五位推荐人物，也可自选统治者。

人物有史实与推拟之分。查阅 [人物与亲缘表](reference/households.csv) 中的 `grade`、`source`、`named_by` 和 `kin_source`，可追溯姓名和亲属关系的依据。另见 [史料索引](reference/sources.psv) 和 [开局正统性](reference/cq_legitimacy.psv)。

想先体验历史事件，只需加载母版和本剧本。另两个模块可按玩法选装。

## 依赖与加载顺序

适用于 CK3 1.21.2 和 [《大梦春秋III》](https://steamcommunity.com/sharedfiles/filedetails/?id=3828404105) 1.21.2.1。请把母版放在播放集最上方，再按下表从上到下启用所选模块。

| 模块 | 依赖关系 | 目录 |
| --- | --- | --- |
| 春秋列国志 · 前636年冬 | 必需 | `cq_scenario` |
| [春秋列国志 · 卿族政治](https://github.com/organization-chunqiu-for-ck3/Chunqiu-Politics) | 可选 | `cq_politics` |
| [春秋列国志 · 局势](https://github.com/organization-chunqiu-for-ck3/Chunqiu-Situations) | 可选 | `cq_situations` |

卿族政治与局势可以分别启用，同时启用可让霸主救援接入朝议、军书和战后贡献结算。完整组合中，局势要排在卿族政治之后。

请为拆分版新建播放集和新存档。避免与旧整合版同时加载。[大梦春秋 V3 Fix](https://github.com/organization-chunqiu-for-ck3/Chunqiu-fix) 面向前770年剧本，与本套件有同路径文件，请放在另一播放集。

## 构建与安装

每个选用的仓库都要单独构建。使用 **Python 3.10 或更高版本**，只需标准库。在本仓库根目录运行下列命令。

```powershell
python -B build.py
```

构建器读取已安装的 CK3 和工坊母版，校验上游文件，在本地复原 752 项差量，输出共 865 个模块文件。若未找到 Steam 库，可将下例路径换成本机实际目录。

```powershell
python -B build.py --parent "E:/Steam/steamapps/workshop/content/1158310/3828404105" --game "E:/Steam/steamapps/common/Crusader Kings III/game"
```

1. 关闭游戏和启动器。将 `dist/mod/cq_scenario/` 与 `dist/mod/cq_scenario.mod` 一起复制到文档目录下的 `Paradox Interactive/Crusader Kings III/mod/`。
2. 重新打开启动器，按上表启用模组，选择前636年冬开局。
3. 若提示上游版本不匹配，请核对提示中的具体文件和母版版本。若输出目录已有其他版本，可用 `--out` 指向一个新的空目录。

## 源码与校验

- [src](src) 存放可编辑的 CK3 脚本及本模块资源。[reference](reference) 是供查证的资料，修改资料表不会自动改写脚本。
- [module.json](module.json) 记录输出清单、散列值与上游差量。差量中的区间在去除 UTF-8 BOM、统一 LF 后按字符位置取值，左闭右开，字符串表示新增内容。
- `python -B build.py --check` 在内存中校验。试改现有 `src` 文件可用 `python -B build.py --dev --out dist/test`，仍会核对上游与差量结果。
- 文件有按加载顺序覆盖的兼容定义。请保留各模块目录与描述符，避免直接把三个源码目录合并。

感谢《大梦春秋III》制作组。此项目是玩家制作的子模组，使用时仍需安装游戏与母版。
