# 现场技能使用示例

## 整理巡检资料

[矿山现场记录整理](field-mining-records/SKILL.md)可将巡检文字、照片和采样记录关联到同一份[现场台账](field-mining-records/assets/field-log.csv)。

> 请用 `$field-mining-records` 按发现时间和地点整理这批巡检材料。区分事件发生时间和补录时间，标出照片与文字记录不一致的地方，保留原始文件名。

## 复核监测曲线中的异常

先用[矿山监测异常识别](field-mining-monitoring/SKILL.md)定位时段，再用[矿山现场问题研判](field-mining-diagnosis/SKILL.md)对照现场证据。可先查看[监测数据样例](field-mining-monitoring/examples/monitoring.csv)。

> 请用 `$field-mining-monitoring` 按随附的项目规则筛查监测记录。列出各事件的起止时间、峰值、测点和原始行号，把缺测时段单独列出。

> 请用 `$field-mining-diagnosis` 对照巡检台账、施工日志和设备检修记录，分别列出支持与反对每种解释的证据，说明还需要补查哪些材料。

## 用合成数据生成微震班报

[深地微震事件质检与班报](field-microseismic-qc/SKILL.md)内置[事件目录](field-microseismic-qc/assets/events.csv)和[班次配置](field-microseismic-qc/assets/shift.json)，可直接演示，无需上传现场数据。

> 请用 `$field-microseismic-qc` 运行内置合成示例，生成图表班报和逐条审计明细。说明爆破记录、重复事件和停采时段分别如何处理。

示例参数仅用于演示。实际项目需使用经核实的监测方案与现场记录，正式预警和施工决策由项目专业人员负责。
