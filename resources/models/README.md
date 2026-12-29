# Subject-detection models, Bird AF Boost models and single-point AF data

Third-party files, unmodified. The tool checks each SHA-256 before using a file. They are not
covered by this repository's GPL notice for its own code; each group keeps its own terms.
第三方文件，未经修改。工具在使用前核对每个文件的 SHA-256。各组文件适用其自身许可。

## Models / 模型

`PCNNP700.BIN`, `PCNNP740.BIN`, `PCNNP744_V4.BIN`, `PCNNP750_CAL.BIN`, `PCNNP754.BIN`, `QDATA_ANI_V2.BIN`, `QDATA_VEH_V2.BIN`; for Bird AF Boost `BIRDFIND.BIN`, `BIRDEXAM.BIN`

- Source: [YCX81/expeed7-models](https://github.com/YCX81/expeed7-models), commit `4b5f8cd16d96eb1477e1054904aabc198cb29973`, folder `optimized_models`
- Copyright (c) 2026 YCX81 and repository contributors
- CC BY-NC-SA 4.0 with a commercial photography and video production exception: [LICENSE](LICENSE), [EXCEPTIONS.md](EXCEPTIONS.md), [NOTICE.md](NOTICE.md)
- They may not be sold or included in paid firmware, card kits, software or installation services. This also applies to firmware built with them. 不得出售，也不得放入收费固件、存储卡套件、软件或刷机服务；含有这些模型的固件同样如此。

## Single-point AF / 单点 AF

`af0447-spans-lite.json`, `patches-lite.json`, `arena_v35.bin`

- Source: [South-Bridge/z8-single-point-subject-detection](https://github.com/South-Bridge/z8-single-point-subject-detection), version v36-lite, folder `data`
- GPL-3.0 ([text](../../LICENSE)); upstream notice: [NOTICE-single-point.txt](NOTICE-single-point.txt)
- Upstream states that some of these files contain short byte sequences or code fragments derived from Nikon firmware, and that permission to redistribute them depends on the jurisdiction. 上游说明其中部分文件含有源自尼康固件的短字节序列或代码片段，能否再分发取决于所在司法辖区。
