# Keyboard Cradle

[English](README.md) | **繁體中文**

藏在鍵盤底下的 3D 列印骨架，把 **Muse65**、**12 鍵 F1–F12 功能列**和 **F20 數字鍵盤**組成一整組。不用膠，每把鍵盤都能單獨取下，USB 接口全部保持暢通。

![組裝完成](renders/perspective.png)

| 爆炸圖 | 兩段式腳架 |
|---|---|
| ![爆炸圖](renders/exploded.png) | ![腳架](renders/side_kickstand_stage2.png) |
| **骨架本體** | **磁吸上蓋** |
| ![骨架](renders/skeleton_bare_perspective.png) | ![上蓋磁鐵](renders/cover_magnet_left.png) |

## 特色

- **三把都是 6.5° 打字角度**，展開兩段式腳架約 10° ／ 12°。
- **免工具：** 骨架兩段用夾扣固定，上蓋用磁鐵吸住，腳架插銷也是印的。
- **不傷鍵盤：** 鍵盤用自己的腳墊坐在 TPU 杯裡，外殼只碰到低位、內襯 TPU 的限位扣。
- **參數化：** 所有尺寸都在 [`build_model.py`](build_model.py)，改數字就能套到你自己的鍵盤。

> ⚠️ **概念版。** 部分尺寸還是推估值，尚未經實體試裝驗證。請先印 [試裝套件](test_kit/)。

## 列印

| 步驟 | 檔案 |
|---|---|
| 1. 試裝 | [`test_kit/`](test_kit/) |
| 2. 正式列印（3 檔版） | [`print_ready/`](print_ready/)，或每盤一檔的 [`print_plates/`](print_plates/) |
| 3. 另外購買 | Ø5 × 2 mm 釹磁鐵 8 顆、少量瞬間膠、（可選）3 mm 矽膠板做止滑墊 |

硬件用 PETG（櫻花粉），軟件用 TPU 95A。給代工的說明與試裝檢查表：[`代工列印說明.md`](%E4%BB%A3%E5%B7%A5%E5%88%97%E5%8D%B0%E8%AA%AA%E6%98%8E.md)。

## 自訂

打開 Blender 5.3，在 Python 主控台執行：

```python
p = r"<repo 路徑>/build_model.py"
exec(open(p, encoding="utf-8").read(), {"__file__": p, "__name__": "__main__"})
```

[`render_views.py`](render_views.py)、[`make_print_plates.py`](make_print_plates.py)、[`mesh_check.py`](mesh_check.py) 用同樣方式執行。

## 文件

- [設計細節](docs/design.zh-TW.md)：布局、結構、腳架、上蓋、走線、檢查結果、零件清單、組裝
- [修改紀錄](CHANGELOG.zh-TW.md)
- [參數](parameters.json) · [檢查報告](check_report.json) · [Blender 檔](keyboard_skeleton_concept.blend) · [零件 STL](stl/) · [渲染圖](renders/)

## 授權

[CC BY-NC-SA 4.0](LICENSE)：標示出處即可自由列印、修改、分享，不可商用。
Muse65、F20 等名稱屬於各自的廠商，本專案與廠商無關。
