# 奶油泰迪与白色西高地模型

两只角色各有独立的可编辑 Blender 场景、连续的身体网格、不同方向的毛发带和独立五官。奶油泰迪附带镂空白围兜与淡黄边饰。西高地的耳朵内侧、头部偏转和面颊绒毛是单独制作的。

## 资产与再生成

- 网格生成采用 NumPy 和 scikit-image 的等值面提取。由 Blender 生成 PBR 材质 GLB，并渲染 5 个透明视角作为 2D 用图集。
- 参考照片只用于观察。生成脚本不读取照片。仓库和发布资产仅包含原创的几何、着色和渲染。
- 坐标使用 Blender Z 向上，犬只面向 -Y。GLB 使用 Y 向上，犬只面向 +Z。足底位于地面。名称 `Coat.Watertight`、`Groom.Wisps`、`Eye.L/R`、`Muzzle.*` 和 `Bib.*` 可用于下一阶段骨骼、蒙皮和表情映射。

在独立输出目录运行以下命令。需要 Python 3.12 和 Blender 4.5 LTS，插件使用 Blender 自带的 glTF 导出器。

```sh
python -m venv .art-venv
.art-venv/bin/pip install 'numpy>=2,<3' 'scikit-image>=0.25,<1' 'Pillow>=11,<14'
.art-venv/bin/python art/pets/sculpt.py /absolute/path/geometry
blender --background --factory-startup --python-exit-code 1 \
  --python art/pets/build_blender.py -- \
  /absolute/path/geometry src/assets/pets /absolute/path/renders /absolute/path/blends
.art-venv/bin/python art/pets/make_atlas.py /absolute/path/renders src/assets/pets
```

发布时资产仍须经过渲染质量、动作匹配和桌面资源开销验收。第一阶段只确认外观及两条渲染入口；骨骼、口型、真实短爪动画和品质档位在确认后进入制作。
