using CodeWalker.GameFiles; using System.Xml;
var cmd=args[0];
if(cmd=="dump"){ var d=File.ReadAllBytes(args[1]); 
  string xml; if(args[1].EndsWith(".ydd")){var y=new YddFile(); RpfFile.LoadResourceFile(y,d,165); xml=YddXml.GetXml(y,args[2]);}
  else if(args[1].EndsWith(".ytd")){var y=new YtdFile(); RpfFile.LoadResourceFile(y,d,13); xml=YtdXml.GetXml(y,args[2]);} else throw new Exception("ext");
  Directory.CreateDirectory(args[2]); File.WriteAllText(Path.Combine(args[2],Path.GetFileName(args[1])+".xml"),xml); }
else if(cmd=="ydd"){ var doc=new XmlDocument(); doc.Load(args[1]); var y=XmlYdd.GetYdd(doc,args[3]); File.WriteAllBytes(args[2],y.Save()); }
else if(cmd=="ytd"){ var doc=new XmlDocument(); doc.Load(args[1]); var y=XmlYtd.GetYtd(doc,args[3]); File.WriteAllBytes(args[2],y.Save()); }
else if(cmd=="ymt"){
  var mb=new MetaBuilder(); mb.EnsureBlock(MetaName.CPedVariationInfo);
  var C=new CPedVariationInfo{bHasDrawblVariations=1,bHasTexVariations=1,bHasLowLODs=0,bIsSuperLOD=0};
  var av=new ArrayOfBytes12(); new byte[]{255,255,255,255,0,255,255,255,255,255,255,1}.AsSpan().CopyTo(System.Runtime.InteropServices.MemoryMarshal.AsBytes(new Span<ArrayOfBytes12>(ref av))); C.availComp=av;
  var comps=new CPVComponentData[2];
  for(int k=0;k<2;k++){ var tx=new CPVTextureData[4]; for(int i=0;i<4;i++){tx[i].texId=0;tx[i].distribution=255;}
    var dr=new CPVDrawblData[1]; dr[0].propMask=1; dr[0].numAlternatives=0; dr[0].clothData=new CPVDrawblData__CPVClothComponentData{ownsCloth=0}; dr[0].aTexData=mb.AddItemArrayPtr(MetaName.CPVTextureData,tx);
    comps[k]=new CPVComponentData{numAvailTex=4,aDrawblData3=mb.AddItemArrayPtr(MetaName.CPVDrawblData,dr)}; }
  C.aComponentData3=mb.AddItemArrayPtr(MetaName.CPVComponentData,comps);
  var ci=new CComponentInfo[2]; byte[] ids={4,11};
  for(int i=0;i<2;i++){ ci[i].pedXml_audioID=JenkHash.GenHash("none"); ci[i].pedXml_audioID2=JenkHash.GenHash("none"); ci[i].pedXml_expressionMods=new ArrayOfFloats5(); ci[i].pedXml_vfxComps=ePedVarComp.PV_COMP_HEAD; ci[i].pedXml_compIdx=ids[i]; ci[i].pedXml_drawblIdx=0; }
  C.compInfos=mb.AddItemArrayPtr(MetaName.CComponentInfo,ci);
  C.propInfo=new CPedPropInfo(); C.dlcName=JenkHash.GenHash(args[1]); mb.AddItem(MetaName.CPedVariationInfo,C);
  foreach(var s in new[]{MetaName.CPedVariationInfo,MetaName.CPedPropInfo,MetaName.CPedPropTexData,MetaName.CAnchorProps,MetaName.CComponentInfo,MetaName.CPVComponentData,MetaName.CPVDrawblData,MetaName.CPVDrawblData__CPVClothComponentData,MetaName.CPVTextureData,MetaName.CPedPropMetaData}) mb.AddStructureInfo(s);
  foreach(var e in new[]{MetaName.ePedVarComp,MetaName.eAnchorPoints,MetaName.ePropRenderFlags}) mb.AddEnumInfo(e);
  var m=mb.GetMeta(); m.Name=args[1]; File.WriteAllBytes(args[2],ResourceBuilder.Build(m,2)); }
else if(cmd=="ymtdump"){ var d=File.ReadAllBytes(args[1]); var e=RpfFile.CreateResourceFileEntry(ref d,0); d=ResourceBuilder.Decompress(d); var y=new PedFile(); y.Load(d,e); Console.WriteLine(MetaXml.GetXml(y.Meta)); }
