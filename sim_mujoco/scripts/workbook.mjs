import fs from 'node:fs/promises'
import {Workbook,SpreadsheetFile,FileBlob} from '@oai/artifact-tool'
const w=Workbook.create(), tabs=[], file='docs/04_URDF缺失参数与部门分工.xlsx'
const text=async p=>await fs.readFile(p,'utf8')
const req=(await text('scripts/requests.txt')).trim().split('\n').map(l=>l.split('|'))
const status={'P0':'#FFB5B5','P1':'#FFCE98','P2':'#FFF09B','P3':'#BDE5FF','未知':'#FFE0DF','已确认':'#C2EBD3','已计算':'#CDE5FF','推断':'#FFF1A6','可计算':'#DCE8FA','待确认':'#FFE0DF','已完成':'#C2EBD3'}
const head='编号 参数类别 具体参数 对应组件或关节 当前已有值 当前证据状态 STEP是否包含 能否从CAD计算 缺失原因 主要负责部门 协助部门 需要提供的内容 单位 建议文件格式 优先级 阻塞的开发阶段 验收要求 补充状态 备注 是否阻塞M0 缺失影响 回填值或文件版本'.split(' ')
const rows=req.map(([pr,owner,helper,cat,key,part,ask,unit,format,check,impact],i)=>{
let geom=/肩座|原点|工具|局部安装|材料与装配|传感器|质量属性/.test(key)
let phase=pr==='P0'?'运动学、仿真、部署':pr==='P1'?'动力学、驱动验证、部署':pr==='P2'?'实机部署、遥操作':'高精度仿真、标定'
return ['R'+String(i+1).padStart(2,'0'),cat,key,part,'待提供',key.includes('局部安装')?'可计算':'未知',geom?'部分几何':'未见定义',geom?'补齐基准或物性后可算部分':'否',({运动学:'静态装配缺少运动约束',动力学:'未提供物性及接触资料',驱动传动:'缺少实装传动与规格',实机部署:'未提供实机标定与接口'})[cat],owner,helper,ask,unit,format,pr,phase,check,'待确认','', '否',impact,'']
})
const facts=[
['文件单位','毫米','已确认','STEP #8','mm'],
['产品及装配关系','21 条产品、20 条装配关系','已确认','STEP 产品和装配记录','条'],
['实体归属','arm_a 105 个，arm_b 106 个','已计算','assembly.json','个'],
['整体尺寸','938.912 × 180.384 × 426.000','已计算','cad_components.csv C00','mm'],
['几何体积合计','2,436,580.184，含重叠部分','已计算','cad_components.csv C00','mm³'],
['均匀体积加权中心','3124.125，2.486，1182.650','已计算','cad_components.csv C00','mm'],
['圆柱面','3289 个，含内侧候选1622个','已计算','cylinders.csv','面'],
['中央框架用途','疑为双肩安装支撑，需核对','推断','arm_b_090.stl 及整体视图','用途'],
['静态网格','211 个闭合网格，836590 个三角形','已计算','validation.json','个']]
for(const [i,[key,val,ev,source,u]] of facts.entries()) rows.push(['G0'+(i+1),'几何依据',key,i===7?'arm_b_090':'本版装配',val,ev,i<2?'是':'几何已含',i===7?'仅能算尺寸':'是',i===7?'未标注功能':'已取得','具身智能组','机械组',i===7?'按 R02 确认中央件固定关系':'保留来源供追溯',u,'项目记录','P0',i===7?'运动学':'无',source,i===7?'待确认':'已完成',source,'否',i===7?'无法确认基准刚体':'无',''])
rows.sort((a,b)=>a[14].localeCompare(b[14]))
const csv=arr=>'\ufeff'+arr.map(r=>r.map(v=>'"'+String(v).replaceAll('"','""')+'"').join(',')).join('\n')+'\n'
await fs.writeFile('parameters/parameter_inventory.csv',csv([head,...rows]))
function sheet(name,title,headers,data,widths,note,editable=[]){
const s=w.worksheets.add(name), n=headers.length,m=data.length, R=(r,c,h=1,b=1)=>s.getRangeByIndexes(r-1,c-1,h,b)
tabs.push([name,headers,data]);s.showGridLines=false
const font={name:'Helvetica Neue',size:10,color:'#233B50'}
R(2,1,m+4,n+1).format.font=font
R(2,1,m+4,n+1).format.verticalAlignment='center'
R(2,1).format.columnWidth=2.83203125
R(2,2).values=[[title]]
R(2,2).format.font={...font,size:14,bold:true}
R(2,2,1,n).format.borders={bottom:{style:'thin',color:'#9BBDCB'}}
R(2,2).format.rowHeight=24
R(3,2).values=[[name]]
R(3,6).values=[[note]]
R(3,6).format.font={...font,italic:true}
R(3,2).format.rowHeight=19
R(5,1).values=[['x']];R(5,1).format.font={...font,color:'#C1D2D9'}
const grid=R(5,2,m+1,n)
grid.values=[headers,...data]
const tab=s.tables.add(grid,true,'M0Table'+tabs.length)
tab.style='TableStyleLight1';tab.showFilterButton=true
grid.format.wrapText=true
R(5,2,1,n).format={fill:'#233B50',font:{...font,bold:true,color:'#FFFFFF'},wrapText:true,horizontalAlignment:'center',verticalAlignment:'center',rowHeight:34}
for(let j=0;j<n;j++){
const col=R(6,j+2,m)
col.format.columnWidthPx=widths[j]||150
if(editable.includes(j)) {col.format.fill='#FFF4D6';col.format.font={...font,color:'#1555A0'}}
if(/优先级|状态/.test(headers[j])){
if(!editable.includes(j))data.forEach((r,i)=>{if(status[r[j]])R(i+6,j+2).format.fill=status[r[j]]})
for(const [key,fill] of Object.entries(status))col.conditionalFormats.add('cellIs',{operator:'equal',formula:'"'+key+'"',format:{fill,font:{bold:true,color:'#233B50'}}})
if(editable.includes(j)) col.dataValidation={rule:{type:'list',values:headers[j]==='证据状态'?['已确认','已计算','可计算','推断','估计','未知','不适用']:['待确认','已提交','需修订','已确认','已完成','不适用']}}
}
}
for(let i=0;i<m;i++){
let lines=Math.max(...data[i].map((v,j)=>Math.ceil([...v].reduce((a,c)=>a+(c.charCodeAt(0)>255?15:8),0)/((widths[j]||150)-20))))
R(i+6,2).format.rowHeight=Math.max(28,lines*17+7)
}
s.freezePanes.freezeRows(5)
s.freezePanes.freezeColumns(n===10?2:n===29||n===21?3:4)
}
sheet('参数需求总表','智臂康护 M0  |  12 月 9 日版双臂装配参数',head,rows,[95,125,186,196,213,128,142,176,202,143,213,350,151,190,100,204,270,140,225,130,200,220],'依据为 12月9日版上身人形.step。未知项待提供，推断项待核对，未采用估计值。P0 先确定运动关系，P1 核对动力与驱动，P2 对接实机，P3 改进精度。',[17,18,21])
for(const dept of ['机械组','嵌入式组']){
let pick=[0,14,2,3,11,12,13,16,10,15,20,21,17,18]
let data=rows.filter(r=>r[9]===dept).map(r=>pick.map(i=>r[i]))
sheet(dept+'需求清单',dept+'需提供的资料',pick.map(i=>head[i]),data,[104,98,196,202,395,155,188,285,216,190,205,235,150,235],'按编号回填版本和确认状态。请把原始文件与表格一并返回，由组长按编号汇总。',[11,12,13])
}
let jh='关节候选ID 正式关节名称 所在机械臂 关节类型 父刚体 子刚体 原点X(m) 原点Y(m) 原点Z(m) 滚转角(rad) 俯仰角(rad) 偏航角(rad) 轴X 轴Y 轴Z 机械零位 机械下限 机械上限 编码器零位 电气方向 电机型号 电机ID 减速比 最大关节速度 最大关节力矩 机械组确认状态 嵌入式组确认状态 备注 来源与版本'.split(' ')
let lh='刚体候选ID 正式刚体名称 对应CAD组件 对应网格 材料 密度(kg/m³) 质量(kg) 质心X(m) 质心Y(m) 质心Z(m) Ixx(kg·m²) Ixy(kg·m²) Ixz(kg·m²) Iyy(kg·m²) Iyz(kg·m²) Izz(kg·m²) 惯量参考坐标系 数据来源 证据状态 机械组确认状态 备注'.split(' ')
await fs.writeFile('parameters/joint_candidates.csv',csv([jh]))
for(const [name,title,h,note] of [['逐关节参数模板','运动副与电机对应记录',jh,'空行不代表自由度。父系原点用 m，姿态用 rad，轴为关节系单位向量。转动用 rad、rad/s、N·m，移动用 m、m/s、N。'],['逐Link动力学参数模板','刚体质量属性记录',lh,'仅填确认分组。质心相对刚体系，惯量请注明参考点与轴向。切勿填写均匀体积中心作为实物质心。']]){
sheet(name,title,h,Array.from({length:32},()=>h.map(()=>'')),h.map(x=>/备注|来源|网格|组件|参考/.test(x)?235:155),note,h.map((_,i)=>i))
}
const tasks=(await text('scripts/tasks.txt')).trim().split('\n').map(s=>s.split('|')).map(([p,t,state,input,dep,helper,out,ok])=>[t,state,input,dep,'具身智能组',helper,out,ok,p,''])
sheet('具身智能组任务与完成条件','具身智能组的交付与依赖','任务 当前状态 已有输入 依赖参数 负责部门 协助部门 预期产物 验收标准 优先级 备注'.split(' '),tasks,[210,132,205,218,144,170,215,320,98,230],'只有静态转换与几何提取在本轮执行。待办工作需在后续阶段另行启动。',[9])
w.recalculate()
console.log((await w.inspect({kind:'sheet',include:'id,name'})).ndjson)
for(const [i,[name,h,d]] of tabs.entries()){
let img=await w.render({sheetName:name,range:'A1:H8',scale:1,format:'png'})
await fs.writeFile('logs/tab'+i+'.png',new Uint8Array(await img.arrayBuffer()))
}
await (await SpreadsheetFile.exportXlsx(w)).save(file)
const copy=await SpreadsheetFile.importXlsx(await FileBlob.load(file))
for(const [name,h,d] of tabs){
let v=copy.worksheets.getItem(name).getRangeByIndexes(4,1,d.length+1,h.length).values
if(JSON.stringify(v.map(r=>r.map(x=>x??'')))!==JSON.stringify([h,...d]))throw Error(name)
console.log(name,d.length,h.length)
}
