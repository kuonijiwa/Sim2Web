from bench import *
import statistics as st, csv
def read(f):return json.loads((OUT/f).read_text(encoding='utf-8-sig'))
def series(key,what,col):return [read(f'runs/{key}/{i}/{what}.json')[col] for i in range(1,4)]
def span(a):
    return f'{st.median(a)} [{min(a)}–{max(a)}]'
rows=[]
add=rows.append
def row(*v):add('| '+' | '.join(str(i) for i in v)+' |')
def table(*cols):
    add('')
    row(*cols)
    row(*['---']*len(cols))
def section(title):add('\n## '+title+'\n')
hist=read('historical.json')
g=read('G.json')
packages=read('packages.json')
wheel=read('wheel.json')
def results(k,mode):return [read(f'web/{k}_{mode}_{i}.result.json') for i in (1,2,3)]
def first(k,mode):return [r['first'] for r in results(k,mode)]
def traffic(k,mode):return [r['bytes']['httpBytes'] for r in results(k,mode)]
def suite(k):return read('checks/'+k+'.json')['exit_code']
def metric(mode,key):return max(v[mode][key] for v in g['geometry'].values())
def size(k):return read(f'runs/{k}/1/size.json')
def fieldlabel(k):return k.replace('Stress_','').replace('_Principal','')
add('# Sim2Web 0.2.2 候选版 · r17 返修核验\n\nSOFTX-D-26-01689 ｜ 2026-12-13 ｜ 仅供作者审阅，未合并、打标或发布。')
section('论文数字对照表')
table('稿件位置','原值','候选版实测 / 修正值','原始证据')
for k,old in zip(NAMES,['84.503','87.879','133.981','66.180','2.856','112.029']):
    row('表 2、3 / '+k+' 完整包 MB',old,format(packages[k]['bytes']/1e6,'.3f')+'（'+str(packages[k]['bytes'])+' B）','[整包](packages.json) · [构建](runs/'+k+'/)')
for k in 'AC':
    for mode,net in [('LAN','LAN'),('baseline','4G')]:
        old=hist['old_web'][k+net]
        row('表 4 / '+k+' '+net+' 首剖面 ms',st.median(old['first']),span(first(k,mode)),f'[r14](historical.json) · [r17](web/{k}_{mode}_1.result.json)')
        row('表 4 / '+k+' '+net+' 首剖面传输 B',st.median(old['bytes']),span(traffic(k,mode)),f'[传输](web/{k}_{mode}_1.result.json)')
cr='crankshaft_subdivide'
cs=size(cr)
row('表 1、算例 G 曲轴 / 单元、源 B','88226、23219703',str(cs['source']['cells'])+'、'+str(cs['source']['bytes']),'[旧](../r14/case_numbers.jsonl) · [新](runs/crankshaft_subdivide/1/size.json)')
row('G / 主面、剖面、包 MB','10026、54、10.215363',f"{cs['layers'][0]['cells']}、{cs['sections']}、{read('runs/crankshaft_subdivide/final.json')['bytes']/1e6}",'[产物](runs/crankshaft_subdivide/)')
row('G / 构建、验证 s','10.251055400120094、4.196031200001016',str(st.median(series(cr,'build','seconds')))+'、'+str(st.median(series(cr,'validate','seconds'))),'[三轮](runs/crankshaft_subdivide/)')
row('§3.3 / G 边偏差占直径 %',read('../r13/T5_sections/abaqus.json')['max_fraction_element_diameter']*100,metric('subdivide','fraction')*100,'[二次边](G.json)')
row('§3.3 / G 剖面中主应力最大偏差占色标 %（共同有效点）',g['sections']['corner']['Stress_Mid_Principal']['max_pct'],g['sections']['subdivide']['Stress_Mid_Principal']['max_pct'],'[同点复测](G.json)')
row('§2 / 模块、Python、查看器、工作台行数','18、约 3500、1200、1100','18、'+'、'.join(str(r['physical']) for r in hist['counts'].values()),'[逐文件](historical.json)')
row('§3.2 / D 开挖面','17004（历史 Sim2Web）','17005，r13 ParaView 没有单独筛出开挖面','[差面](caseD.json)')
row('§3.3 / 5M 峰值与构建','3.7 GB、50 s（r13）','旧值约 3.66 GiB，本轮 '+str(read('runs/5M/1/build.json')['peak_wset'])+' B、'+str(read('runs/5M/1/build.json')['seconds'])+' s','[r13](historical.json) · [复测](runs/5M/1/build.json)')
row('§3.3 / 回归通过数（Python、查看器、工作台、真实）','r16 的 73、8、7、8','76、11、7、8','[日志](checks/)')
row('§3.3 / T1 两种模式','25 个合成模型','full 25/25、sampled 25/25，均无缺面或多面','[full](full/synthetic.csv) · [sampled](sampled/synthetic.csv)')
row('§4 / 已知分组试验','无 4×4 分组真值对照','标签选中 12 个开挖单元，24 个目标面全部保留，另含 28 面','[逐面](grouped.json)')
row('§4 / 网络韧性','未测请求重置','6/6 次恢复，含 60/60 次后续切换，未测 HTTP 丢包','[记录](web/)')
row('§3.3 / Linux 系统','Ubuntu','Debian GNU/Linux 13.7','[主机与浏览器](../r15_dot/REPORT_r15_dot.md)')
row('表 4 / r14 Sim2Web 冷启动次数','每条件 3 批','每批 3 次，共 9 次。r17 每条件 3 次','[逐次](historical.json)')
add('\n下表计时均为中位数 [最小–最大]，跨轮中位数不代表性能保证。MB 为十进制。每个测试目录中的 JSON 给出原始浮点数、命令、退出码、启动前 CPU 占用与可用内存。Windows 本机独立进程串行计时，保留系统和桌面应用，未达到完全无后台进程状态。各项墙钟耗时含进程启动。[工作站硬件](../r16/workstation.json) 为同机历史记录。以实测负载为准。版本基线见 [wheel](wheel.json)。')
section('A 软件改进')
add('### A1 二次实体\n\n[导出脚本](../../../tools/abaqus_odb_to_vtu.py) 默认 subdivide。C3D10 用六个中节点，C3D15 补三个四边形面心，C3D20 补六面心和体心。每个母单元生成八个线性子单元，共享面心复用。原节点的 U、S 直接保留，新增节点按母单元形函数计算。质心应力按母单元复制。Source_Cell_ID 在实例内指向母单元，VTU_Cell_ID 用于核验子单元，Interpolated_Node 标记插值节点。不支持的连续体报错，非实体跳过并提示。')
table('算例 / 模式','源单元','面','剖面','包 B','构建 s','完整验证 s','退出码')
for k in ('crankshaft_corner',cr,'plate_corner','plate_subdivide'):
    s=size(k)
    row(f'[{k}](runs/{k}/)',s['source']['cells'],s['layers'][0]['cells'],s['sections'],read(f'runs/{k}/final.json')['bytes'],span(series(k,'build','seconds')),span(series(k,'validate','seconds')),str(series(k,'build','exit_code'))+' / '+str(series(k,'validate','exit_code')))
add('\n整包大小为第三轮安装最终查看器后的实测字节数（各 runs 子目录的 final.json）。三轮计时含当轮前端文件复制，后续仅替换查看器静态资源，VTP 重新比对。')
table('配置','三轮逐位不符数组合计','三轮最大预算比值','失败条数')
for k in ('crankshaft_corner',cr,'plate_corner','plate_subdivide'):
    results_g=[read(f'runs/{k}/{i}/validation/validation_summary.json') for i in [1,2,3]]
    stages=[stage for result in results_g for stage in result['stages'].values()]
    row(k,sum(x['exact_mismatches'] for x in stages),max(v['relative_error'] for x in stages for group in x['relative_error_budget']['fields'].values() for v in group.values()),sum(len(x['failures']) for x in results_g))
add('\n[精度脚本](accuracy.py) 使用 r13 ODB 原始连接构建高阶 VTK 参考。按原角点版外表面、原剖面两套面心固定空间位置。三个网格各用 vtkProbeFilter 与 vtkCellLocatorStrategy，仅比较三者均命中的点。先插值六分量再求特征值。分母统一为 r13 对应字段全色标跨度。RMS 为模型原单位，ODB 不提供单位制。')
for group in ['surface','sections']:
    r=g[group]
    add(f"\n**{group}** 共 {r['locations']} 点，角点、细分、高阶各有效 {r['valid_per_grid']}，共同有效 {r['valid_all']}。不能把未命中点算作零误差。")
    table('字段','角点最大 %','角点 RMS','细分最大 %','细分 RMS')
    for key in r['corner']:
        row(fieldlabel(key),*[r[m][key][v] for m in ['corner','subdivide'] for v in ['max_pct','rms']])
add('\n两套共同有效点上的位移模量与三个主应力最大误差和 RMS 都降低。曲轴新增 14048 个中心节点，板件从 925 到 7400 个单元，板件 S 是 ELEMENT_NODAL 平均值。曲轴剖面中主应力仍有约 16% 的最大偏差。不能将相对于导出 VTU 的 5e-5 预算解释成相对于二次 ODB 的误差界。')
add('\n本次以双精度计算边的距离，角点比例末位与使用源坐标精度的 r13 有差异。几何量按二次边中点至弦段距离计算，细分后分别在两段的参数中点检查。按母单元角点最大间距归一化。该量描述曲边，不代表全表面 Hausdorff 距离。')
table('模式','最大边偏差','最大偏差 / 单元直径')
for m in ['corner','subdivide']:row(m,metric(m,'d'),metric(m,'fraction'))
add('\n### A2 可见对象极值与冷启动\n\n搜索可见且不透明度大于零的对象，支持指定图层或剖面。按字段关联遍历有效点或单元，忽略非有限值，等值取先遇到的位置。色标截断不改变取值。相机对准标记，拾取面板显示数值和来源。剖面插值顶点显示局部编号和源单元。')
table('浏览器','最小主应力 / 全部可见','位移模量最大 / 当前剖面','实测')
for e in ['Chrome','Edge','Firefox']:
    name='web/A_'+e+'_1'
    r=read(name+'.result.json')
    row(e+' '+r['browser'],f'[截图]({name}_minimum.png)',f'[截图]({name}_maximum.png)',f"[{r['ok']}]({name}.result.json)")
add('\n[独立核对](extrema.json) 从实际请求的 VTP 读取全数组，在 P5–P95 截断下比较两个极值和所属源单元编号。屏幕定位环用于提示被其他几何体遮住的焦点。')
for e,rec in read('extrema.json').items():
    add(f"\n- {e} "+'，'.join(f"{name} {v['expected']}（源单元 {v['source']}，数值与来源均一致 {v['value_ok'] and v['owner_ok']}）" for name,v in rec.items()))
table('首剖面','r16 ms','r17 ms','中位差 ms')
for k in 'AC':
    for a,b in [('r16LAN','LAN'),('r164G','baseline')]:
        x,y=first(k,a),first(k,b)
        row(k+' '+b,span(x),span(y),st.median(y)-st.median(x))
add('\n正差表示本次较慢。A 的 4G 和 C 的 LAN 中位数比同机基线慢约 101 和 106 ms，另外两项较快。不能确认没有退步，也无法由三次测量判定差异由代码引起。表头对照用历史 r14，以上配对使用同机 r16 前端。首次传输为 CDP 在 firstRender 前完成的 HTTP 编码字节，包含 r6 镜头辅助层。保留 r14 的机位与首剖面，关闭预取。\n\n### A3 断连恢复\n\n[旧版](web/A_before_1.result.json) 首次剖面被重置后停在 Failed to fetch。索引与 VTP 对瞬时读取失败、408、429 和 5xx 在 250、500 ms 后最多各重试一次，显示状态。永久错误不重试，耗尽后显示失败。见 [实现](../../../viewer/src/lib/request.js) 和下节注入记录。')
section('B 补充测试')
add('### B1 分组和零应力\n\n[生成与逐面核对](groups.py) 采用 4×4 列、每列 3 个 HEX8。中部 2×2 贯穿三层，解析边界为四壁 24 个单位四边形。角部一列与岩体分离，三格严格零应力。另有一列 Sxx 分别为 1e-6、1e-4、1e-3 MPa，其余应力为零。按完整顶点集合及重数比较，判据为所有分量的绝对值严格小于阈值。')
table('实际配置','MPa','发布面','多出','缺少','误判岩体格','标签 Jaccard','严格零格','近零保留格')
for r in read('grouped.json'):
    di=r['diagnostics']
    row(r['strategy'],r['threshold'],r['faces'],r['extra'],r['missing'],len(r['false_positives']),di['label_agreement']['jaccard'],di['zero_stress_cells'],di['near_null_retained_cells'])
add('\n[逐面记录](grouped.json) 中 zero_rock、false_positives 是试验脚本给出的真值和误判 ID。软件只报告严格零格总数和近阈值保留数，没有逐格告警清单。label_agreement 比较实际掩码与标签，标签命中时的 1 是自比较。只有用应力规则且指定标签时才反映两者冲突。脱开块没有共用边界，开挖面计数本身也可能漏报误判。选面保留接触空区顶点的相邻面，标签模式多出的 28 面中上下口缘各 11 面，脱开块原位置旁的两个竖壁各 3 面。不能用标签命中率代替边界精度。')
table('输入','单元数组','点数组')
for k,v in read('inventory.json').items():row(k,', '.join(v['cell']),', '.join(v['point']))
add('\nA 的 Default 数字分组按代码列出 [判空数, 总数] '+str(read('inventory.json')['A']['void_total'])+'。原配置明确按 null 区零应力判别，没有把数字槽解释成开挖标签。手册与数据见 [命令和出处](sources.md)、[源数组](inventory.json)。')
add('\n### B2 单客户端与并发\n\n[脚本](network.mjs) 采用 Chrome CDP，4G 为下行 20、上行 5 Mbit/s，延迟 50 ms。抖动为 CDP 30 ms 基础延迟，每次请求再等待伪随机的 0–40 ms，属于请求级近似。中断工况重置首个剖面请求一次。每次使用新进程和冷缓存，访问十个新位置。切换列统计三轮各十次中位数的中位数和范围。')
table('算例 / 工况','首剖面 ms','新位置 ms','首剖面成功','切换成功','重试提示轮次')
for k in 'AC':
    for mode in ['LAN','baseline','jitter','interrupt']:
        data=results(k,mode)
        switches=[v['switches'] for v in data]
        row(f'[{k} {mode}](web/{k}_{mode}_1.result.json)',span(first(k,mode)),span([st.median([v['ms'] for v in batch]) for batch in switches]),str(sum(bool(v.get('first')) for v in data))+'/3',str(sum(map(len,switches)))+'/30',sum(any('Retrying' in x for x in v['retry']) for v in data))
add('\n24/24 次首剖面、240/240 次非缓存切换成功。6/6 次单次重置出现重试提示并恢复。客户端吞吐和页面渲染的口径不同，不应直接互换。')
add('\nChrome 接受 packetLoss 字段，但官方仅声明 WebRTC 丢包，未做 1% HTTP 丢包模拟。以上条件不等于现场蜂窝网络。初次试跑在路由回调内重设 CDP 导致超时，改用上述方法。Edge 启动器提前退出，改为使用该测试专用的临时配置的浏览器实例。两轮显示校对先后修复了焦点被遮挡、长数值裁切和标签重叠。[初查](preflight/) 和 [排版核查](layout_check/) 属于调试记录，未纳入最终计时。\n\n[并发脚本](parallel.py) 采用 Caddy 2.10.2，Windows 本地回环不限速。每轮新进程，每客户端独立 HTTP/1.1 连接，按浏览器实际文件清单串行下载未压缩资源并核对字节数，同轮客户端同步起跑。p95 用最近秩，CPU 按单核折算，短时钟量化可能得到零。内存为服务器峰值工作集。')
table('客户端','每人 B','轮内中位 ms','轮内 p95 ms','CPU %','峰值 B','总失败')
for n in (1,10,20,50):
    batch=[read(f'parallel/{n}_{i}.result.json') for i in (1,2,3)]
    row(n,sum(batch[0]['files'].values()),*[span([v[j] for v in batch]) for j in ['median_ms','p95_ms','cpu_percent_one_core','server_peak']],sum(v['failures'] for v in batch))
table('5 个独立无头 Chrome 同开 A','各客户端首剖面 ms','中位 [范围]')
for i in (1,2,3):
    b=read(f'parallel/5_{i}.result.json')
    row(i,', '.join(str(v.get('ms','失败')) for v in b),span([v['ms'] for v in b if 'ms' in v]) if any('ms' in v for v in b) else '全部失败')
add('\n243 个客户端完整下载全部成功。五浏览器并发为三轮共 15 个独立实例，均完成首剖面。服务器 CPU 为进程时钟增量，不应把零读数解读为服务器不消耗 CPU。')
section('C 核查')
add('**C1–2** [r13 回放脚本](../r13/T6_comparison/pv_workflow.py) 的 seconds_open_to_html 从打开 VTU 到写出 Glance HTML，含滤镜与循环创建剖面，不含界面人工时间和启动 pvpython。按 [动作清单](../r13/T6_comparison/) 的非默认操作计，着色或重置若未单列就不另加。重排列为额外工作量。[循环示例](pv_loop.py) 从实测脚本抽取，含以字符串写入的过滤器，共 '+str(hist['loop_lines'])+' 个物理行，依赖原 job.json 及 Glance 模板。只做语法检查，不把行数等同操作数。')
table('案例','基本','剖面','导出','重排','默认 / 正确','默认 s','重排 s')
for k,v in hist['actions'].items():
    x=v['corrected']
    row(k,x['basic'],x['sections'],x['export'],x['order'],str(v['default']['total'])+' / '+str(x['total']),span(v['default']['seconds']),span(x['seconds']))
add('\n**C3** [计时包装](profile_build.py) 只在外部记录。接触剔除单列，VTP 写入与 index 合并。其他涵盖字段、分组、质量检查、后处理及 CLI 内部开销。进程总耗时另含解释器及模块装载。各列中位数不能直接相加。')
table('s','读取','提面','接触','剖切插值','写入','其他','总进程')
for k in NAMES:
    items=[]
    for i in (1,2,3):
        r=json.loads((OUT/f'runs/{k}/{i}/build.log').read_text(encoding='utf8',errors='replace').split('R17_TIMINGS ')[-1])
        items.append([r.get('read',0),r.get('surface',0),r.get('contacts',0),r.get('cut',0),r.get('vtp',0)+r.get('index',0),r['other']])
    row(f'[{k}](runs/{k}/)',*[span(l) for l in zip(*items)],span(series(k,'build','seconds')))
add('\n**C4** [手册版本、原句、链接与读取方式](sources.md)。Itasca 命令页没有明列应力顺序。实际使用分量名，或与显式声明核对。\n\n**C5** [r13 D 动作记录](../r13/T6_comparison/D_pv_actions.json) 是 105508 个通用表面，未隔离开挖面。[r4](../../comparison_paraview_glance/windows_r4/comparison_results.json) 的 17004 为历史 Sim2Web 结果。新版 17005，面积 6418.370313161871 m²。旧规则在两侧偏移 0.02√面积检查实体，新版要求限定间距和覆盖。[唯一新增三角形](caseD.json) 的源单元为 463972，面积 6.759826514581602e-06 m²。[逐点回放](D_rule.json) 的旧偏移为 5.200128316189205e-05 m。两侧共 8 次命中都指向 463972 自身，未证明有另一个实体。现行 sampled 和 full 均排除自身命中并保留该面。')
add('\n**C6** 源目录递归物理行数，含空行和注释，排除生成目录和测试，见 [逐文件清单](historical.json)。')
table('目录','文件数','行','非空')
for k,v in hist['counts'].items():row(k,v['total'],v['physical'],v['nonblank'])
add('\n**C7** [r15-dot](../r15_dot/REPORT_r15_dot.md) 是 Debian GNU/Linux 13.7，无限速回环，软件渲染。Chromium 151 / Firefox 153 首剖面中位数为 A 1.174 / 1.934 s、C 0.833 / 1.122 s。\n\n**C8** [r14 原始记录](../r14/web/) 的每个条件 3 个编号文件，每个含 3 个 cold 记录，合计 9，未重复计入汇总文件。\n\n**C9** 对 [full](full/synthetic.csv) 和 [sampled](sampled/synthetic.csv) 分别执行 25 个 T1，按顶点及重数核验。')
for m in ('full','sampled'):
    r=list(csv.DictReader((OUT/m/'synthetic.csv').open()))
    add(f"\n- {m} 共 {len(r)}，多出 {sum(int(x['extra']) for x in r)}，缺少 {sum(int(x['missing']) for x in r)}。")
v=hist['scale']
add(f"\n**C10** [r13 5M](../r13/T9_scale/) 峰值工作集 {span(v['peak'])} B，中位数 {st.median(v['peak'])/2**30} GiB，不能标成 3.7 十进制 GB。构建 {span(v['seconds'])} s，首帧 {span(v['first'])} ms。")
build=read('runs/5M/1/build.json')
validate=read('runs/5M/1/validate.json')
add(f"\n按 C10 的一次复跑要求，[候选版 5M](runs/5M/1/) 构建 {build['seconds']} s，峰值 {build['peak_wset']} B，完整验证 {validate['seconds']} s，退出 {build['exit_code']} / {validate['exit_code']}。首帧沿用 r13。")
section('D 文档与元数据')
add('[README](../../../README.md)、[配置说明](../../../docs/CONFIGURATION.md)、[验证边界](../../../docs/VALIDATION.md) 和 [变更记录](../../../CHANGELOG.md) 覆盖两种接触检查、ODB、极值、误差预算与限制。CITATION.cff 已为 0.2.2，补齐 .zenodo.json。作者仅 Yongjin Cheng、Weijiang Chu、HydroChina Itasca。')
section('E 证据整理')
add('[审稿索引](../README.md) 对应两位审稿人共 20 项。历史归档保留原脚本路径和当时的失败记录，见 [清单](archive_inventory.json)。[逐对象核验](archive_check.json) 包括 1278 个历史文件和其中 33 个 LFS 图像，差异数 0。未收录私有 ODB、模型与完整网站。')
section('F 回归与候选包')
table('套件','命令退出','结果')
for key in ['test_viewer','test_workbench','build','python','realdata','groups','accuracy','D_rule','probe','parallel','wheel','install','import_wheel']:
    log=(OUT/'checks'/(key+'.log')).read_text(encoding='utf8',errors='replace')
    lines=[l for l in log.splitlines() if any(s in l for s in [' passed','# pass ','# fail ','ℹ pass ','ℹ fail '])]
    row(f'[{key}](checks/{key}.log)',suite(key),' / '.join(lines[-2:]) or '见日志')
add('\n[首次 Python 回归](checks/python_first.log) 的标准楔体体积断言失败。独立重建 VTK 标准楔体后复现 −0.5。测试改为逐子单元检查有向雅可比行列式，未为此改动导出代码。[真实曲轴的方向抽查](orientation.log) 逐单元取四点计算行列式，负值计数为零。')
table('VTP','每轮文件数','三轮不一致数','最终换装查看器后不一致')
for k in NAMES:row(f'[{k}](runs/{k}/3/hashes.json)',packages[k]['files'],sum(map(len,series(k,'hashes','differences'))),len(packages[k]['differences']))
add('\n三轮每轮 737 个，2211 次逐文件 SHA-256 比较。[元数据复核](metadata.json) 逐例由相同 YAML 加各自的 output.dir 复算 config_sha256，独立目录改变路径哈希，其他差异逐键记录。没有覆写基线或修改哈希。三轮构建为外部计时包装，最终包采用第三轮产物安装正式候选前端，整包大小按换装后实数计算。')
add(f"\n候选 {wheel['name']}，{wheel['bytes']} B，SHA-256 `{wheel['candidate']}`。基线 `{wheel['baseline']}`。[安装和一致性](wheel.json)。[wheel 复测](checks/installed_tests.log) 见独立安装路径及回归日志。初次打包时旧 build 目录残留了过期 CSS，核验拒收。已在全新目录重建，逐项检查源码、前端清单与网站字节。pyproject.toml 补齐已在 CITATION.cff 中列出的 HydroChina Itasca，未改三位作者的引用顺序。未发布，无新 DOI。")
section('需要作者决定的事项')
add('1. 是否接受曲轴细分后的残余误差、取样覆盖率与体积代价，并采用共同有效点结果。\n2. 是否另行收紧开挖面的顶点邻接规则、增加零应力岩体 ID 告警。当前保持 A–F VTP 不变。\n3. 是否接受加载时差及测试边界。未核验真实蜂窝丢包、广域网并发或 macOS。\n4. 审阅后另行决定是否发布 0.2.2。')
(OUT/'r17_REPORT.md').write_text('\n'.join(rows)+'\n',encoding='utf8')
