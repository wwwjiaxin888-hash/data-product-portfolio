import {Workbook,SpreadsheetFile} from '@oai/artifact-tool'
import fs from 'node:fs'
const path=process.argv[2],z=JSON.parse(fs.readFileSync(path,'utf8')),w=Workbook.create()
function sheet(name,rows,widths){
 const s=w.worksheets.add(name),r=s.getRangeByIndexes(0,0,rows.length,widths.length)
 r.values=rows;r.format.rowHeight=25;r.format.columnWidth=15
 widths.forEach((v,i)=>s.getRangeByIndexes(0,i,rows.length,1).format.columnWidth=v)
 s.getRangeByIndexes(0,0,1,widths.length).format={fill:'#143451',font:{bold:true,color:'#FFFFFF'},rowHeight:30}
 s.getRangeByIndexes(1,0,1,widths.length).format.fill='#CEF1E8'
 s.freezePanes.freezeRows(1)
 return s
}
if(z.tests)sheet('验收记录',z.tests,[10,25,44,54,16])
else{
const rows=[z.total,...z.detail].map(r=>[r.category,r.base,r.current,r.delta,r.share,...r.pv,...r.cart,...r.buyers,...r.ratio])
const s=sheet('购买行为',[['范围',...z.dates,'变化次数','净贡献','基期浏览人数','当期浏览人数','基期加购人数','当期加购人数','基期购买人数','当期购买人数','基期购览比','当期购览比'],...rows],Array(13).fill(17))
for(const c of ['E','L','M'])s.getRange(c+'2:'+c+(rows.length+1)).setNumberFormat('0.00%;[Red](0.00%);0.00%')
sheet('口径',[['指标','说明'],['购买次数','北京时间自然日内 buy 行数，无订单编号。'],['人数','按用户分别去重，不能跨品类求和。'],['净贡献','品类变化除以全站变化。负数代表抵消，分母为零留空。'],['购览比','购买人数除以浏览人数，分母为零留空。'],['来源 SHA256',z.sha256]],[22,82])
}
await (await SpreadsheetFile.exportXlsx(w)).save(path.replace(/json$/,'xlsx'))
