package sv.zuno.geomovil;
import android.app.*;
import android.content.*;
import android.graphics.*;
import android.graphics.drawable.GradientDrawable;
import android.media.ExifInterface;
import android.net.Uri;
import android.os.Bundle;
import android.provider.MediaStore;
import android.view.*;
import android.widget.*;
import java.io.*;
import java.util.*;
import java.util.zip.*;
import org.json.*;

public class Main extends Activity {
 final int bg=0xff091522, panel=0xff14283b, mint=0xff74edc5, white=0xfff3f8ff, muted=0xffb4c8da;
 LinearLayout root,results;
 ScrollView scroll;
 Uri uri;
 byte[] jpg;
 int version;
 
 int dp(int x){return Math.round(x*getResources().getDisplayMetrics().density);}
 GradientDrawable shape(int c){GradientDrawable d=new GradientDrawable();d.setColor(c);d.setCornerRadius(dp(17));return d;}
 void add(LinearLayout parent, View child,int height){
  LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-1,height);p.bottomMargin=dp(11);parent.addView(child,p);
 }
 TextView label(LinearLayout parent,String s,int size,int color){
  TextView t=new TextView(this);t.setText(s);t.setTextSize(size);t.setTextColor(color);t.setLineSpacing(dp(2),1);
  if(size>=20||size<=13)t.setTypeface(Typeface.DEFAULT_BOLD);
  if(size==13)t.setLetterSpacing(.11f);
  if(size==16)t.setTextIsSelectable(true);
  add(parent,t,-2);return t;
 }
 void button(LinearLayout parent,String title,boolean primary,Runnable action){
  Button b=new Button(this);b.setAllCaps(false);b.setText(title);b.setTextSize(16);b.setTextColor(primary?bg:white);
  b.setBackground(shape(primary?mint:panel));b.setPadding(dp(10),dp(12),dp(10),dp(12));b.setMinHeight(dp(53));
  b.setOnClickListener(v->action.run());add(parent,b,-2);
 }
 void toast(String msg){Toast.makeText(this,msg,Toast.LENGTH_LONG).show();}
 void link(String url){try{startActivity(new Intent(Intent.ACTION_VIEW,Uri.parse(url)));}catch(Exception e){toast("No hay navegador disponible.");}}
 void map(LinearLayout p,String q){button(p,"Ver en Google Maps",false,()->link("https://www.google.com/maps/search/?api=1&query="+Uri.encode(q)));}
 public void onCreate(Bundle b){
  super.onCreate(b);
  scroll=new ScrollView(this);scroll.setBackgroundColor(bg);
  if(android.os.Build.VERSION.SDK_INT>=30)getWindow().setDecorFitsSystemWindows(false);
  scroll.setOnApplyWindowInsetsListener((v,w)->{
   android.graphics.Insets i=w.getSystemWindowInsets();
   v.setPadding(i.left,i.top,i.right,i.bottom);return w;
  });
  root=new LinearLayout(this);root.setOrientation(1);root.setPadding(dp(21),dp(25),dp(21),dp(30));scroll.addView(root);setContentView(scroll);
  Uri input=b!=null?b.getParcelable("uri"):Intent.ACTION_SEND.equals(getIntent().getAction())?getIntent().getParcelableExtra(Intent.EXTRA_STREAM):null;
  if(input!=null&&"content".equals(input.getScheme()))load(input);else home();
 }
 protected void onSaveInstanceState(Bundle b){super.onSaveInstanceState(b);b.putParcelable("uri",uri);}
 void home(){
  version++;uri=null;jpg=null;root.removeAllViews();scroll.scrollTo(0,0);
  label(root,"GEO SLEUTH    /    SV",13,mint);
  label(root,"¿Dónde se tomó?",30,white);
  label(root,"Buscá pistas en una foto o compartila desde tu galería.",16,muted);
  ImageView logo=new ImageView(this);logo.setImageDrawable(getApplicationInfo().loadIcon(getPackageManager()));logo.setBackground(shape(0xff102438));add(root,logo,dp(183));
  button(root,"Elegir una foto",true,()->{
   Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("image/*");
   startActivityForResult(i,1);
  });
  label(root,"La primera revisión ocurre en tu teléfono. Vos decidís si enviás una copia para analizarla con IA.",15,muted);
  button(root,"Consultar prefijo internacional",false,this::lookup);
  button(root,"Proyecto y licencias",false,()->link("https://github.com/zunosv/geo-sleuth-android"));
 }
 protected void onActivityResult(int request,int result,Intent i){
  super.onActivityResult(request,result,i);
  if(result!=RESULT_OK||i==null||i.getData()==null)return;
  if(request==1)load(i.getData());
  if(request==2&&jpg!=null)export(i.getData());
 }
 String country(String digits){
  try(InputStream in=getAssets().open("calling_codes.json");Scanner sc=new Scanner(in,"UTF-8")){
   JSONObject codes=new JSONObject(sc.useDelimiter("\\A").next());
   JSONArray a=codes.optJSONArray(digits.replace("+","").trim());
   if(a==null)return "";
   StringJoiner j=new StringJoiner(", ");for(int i=0;i<a.length();i++)j.add(a.getJSONObject(i).getString("country"));
   return j.toString();
  }catch(Exception e){return "";}
 }
 void lookup(){
  EditText e=new EditText(this);e.setHint("+503");e.setInputType(3);
  new AlertDialog.Builder(this).setTitle("Prefijo de país").setView(e).setPositiveButton("Consultar",(d,w)->{
   String result=country(e.getText().toString());toast(result.isEmpty()?"Prefijo desconocido":result);
  }).setNegativeButton("Cerrar",null).show();
 }
 void load(Uri u){
  home();uri=u;int ticket=version;
  root.removeAllViews();label(root,"Leyendo la foto…",20,mint);
  new Thread(()->{
   try{
    Bitmap image=ImageDecoder.decodeBitmap(ImageDecoder.createSource(getContentResolver(),u),(decoder,info,src)->{
     int w=info.getSize().getWidth(),h=info.getSize().getHeight();
     double scale=Math.min(1,1920.0/Math.max(w,h));
     decoder.setTargetSize(Math.max(1,(int)(w*scale)),Math.max(1,(int)(h*scale)));
     decoder.setAllocator(ImageDecoder.ALLOCATOR_SOFTWARE);
    });
    ByteArrayOutputStream stream=new ByteArrayOutputStream();image.compress(Bitmap.CompressFormat.JPEG,91,stream);
    float[] gps=new float[2];boolean found=false;String info="";
    for(int attempt=0;attempt<2&&!found;attempt++){
     try(InputStream in=getContentResolver().openInputStream(attempt==0?MediaStore.setRequireOriginal(u):u)){
      ExifInterface ex=new ExifInterface(in);found=ex.getLatLong(gps);
      info=ex.getAttribute(ExifInterface.TAG_MODEL);if(info==null)info="";
      String date=ex.getAttribute(ExifInterface.TAG_DATETIME_ORIGINAL);if(date!=null)info+="  "+date;
     }catch(Exception ignored){}
    }
    String coords=found&&Math.abs(gps[0])<=90&&Math.abs(gps[1])<=180?String.format(Locale.US,"%.6f, %.6f",gps[0],gps[1]):"";
    String description=info;
    runOnUiThread(()->{if(ticket==version){jpg=stream.toByteArray();show(image,coords,description);}});
   }catch(Exception|OutOfMemoryError e){runOnUiThread(()->{if(ticket==version){home();toast("No se pudo leer. Probá con un JPEG o PNG local.");}});}
  }).start();
 }
 void show(Bitmap image,String gps,String description){
  root.removeAllViews();label(root,"GEO SLEUTH    /    ANÁLISIS",13,mint);
  ImageView preview=new ImageView(this);preview.setImageBitmap(image);preview.setBackground(shape(panel));add(root,preview,dp(205));
  label(root,gps.isEmpty()?"Sin GPS visible":"GPS de la foto",23,white);
  if(!description.isEmpty())label(root,description,15,muted);
  if(!gps.isEmpty()){label(root,gps,16,mint);map(root,gps);}
  else{
   label(root,"La imagen puede no tener coordenadas o Android podría ocultarlas.",15,muted);
   if(checkSelfPermission("android.permission.ACCESS_MEDIA_LOCATION")!=0)
    button(root,"Permitir leer GPS de la foto",false,()->requestPermissions(new String[]{"android.permission.ACCESS_MEDIA_LOCATION"},3));
  }
  button(root,"Analizar con IA · API",true,this::askKey);
  results=new LinearLayout(this);results.setOrientation(1);add(root,results,-2);
  label(root,"GEO SLEUTH COMPLETO",13,mint);
  label(root,"Prepará un ZIP con una copia JPEG sin EXIF y las herramientas originales para un agente con Python. El análisis se ejecuta fuera de la app.",15,muted);
  button(root,"Guardar caso con scripts",false,()->startActivityForResult(new Intent(Intent.ACTION_CREATE_DOCUMENT).setType("application/zip").putExtra(Intent.EXTRA_TITLE,"Caso-GeoSleuth.zip"),2));
  button(root,"Abrir GitHub Codespaces",false,()->link("https://codespaces.new/zunosv/geo-sleuth-android"));
  button(root,"Compartir foto con otra app",false,this::share);
  button(root,"Consultar prefijo internacional",false,this::lookup);
  button(root,"Elegir otra foto",false,this::home);
 }
 public void onRequestPermissionsResult(int n,String[] p,int[] g){super.onRequestPermissionsResult(n,p,g);if(n==3&&g.length>0&&g[0]==0&&uri!=null)load(uri);}
 void share(){
  new AlertDialog.Builder(this).setTitle("Compartir el original").setMessage("La app que elijas podrá leer la foto y los metadatos disponibles. También se copiará la consulta para que la pegues si hace falta.").setPositiveButton("Continuar",(d,w)->{
   getSystemService(ClipboardManager.class).setPrimaryClip(ClipData.newPlainText("Consulta",Vision.prompt));
   Intent send=new Intent(Intent.ACTION_SEND).setType("image/*").putExtra(Intent.EXTRA_STREAM,uri).putExtra(Intent.EXTRA_TEXT,Vision.prompt).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
   startActivity(Intent.createChooser(send,"Enviar a ChatGPT u otra app"));
  }).setNegativeButton("Cancelar",null).show();
 }
 void export(Uri file){
  byte[] data=jpg;
  new Thread(()->{
   try(ZipInputStream src=new ZipInputStream(getAssets().open("agent.zip"));ZipOutputStream dst=new ZipOutputStream(getContentResolver().openOutputStream(file,"wt"))){
    ZipEntry entry;byte[] buf=new byte[8192];
    while((entry=src.getNextEntry())!=null){
     dst.putNextEntry(new ZipEntry(entry.getName()));int n;while((n=src.read(buf))!=-1)dst.write(buf,0,n);dst.closeEntry();
    }
    dst.putNextEntry(new ZipEntry("foto.jpg"));dst.write(data);dst.closeEntry();
    dst.putNextEntry(new ZipEntry("CASO.txt"));dst.write(("Usá .agents/skills/geo-sleuth/SKILL.md con foto.jpg. Sin búsqueda inversa hasta recibir consentimiento. "+Vision.prompt).getBytes("UTF-8"));dst.closeEntry();dst.finish();
   }catch(Exception e){runOnUiThread(()->toast("No se pudo guardar el caso."));return;}
   runOnUiThread(()->{if(!isFinishing()&&!isDestroyed())new AlertDialog.Builder(this).setTitle("Caso guardado").setMessage("Adjuntá el ZIP a un agente con terminal y Python. Pedile que descomprima el caso y siga CASO.txt. En una computadora con Codex también podés ejecutar bash analizar.sh dentro del caso extraído.").setPositiveButton("Listo",null).show();});
  }).start();
 }
 void askKey(){
  EditText e=new EditText(this);e.setInputType(129);e.setHint("Clave de API de OpenAI");e.setSaveEnabled(false);e.setImportantForAutofill(View.IMPORTANT_FOR_AUTOFILL_NO);
  new AlertDialog.Builder(this).setTitle("Estimación visual").setMessage("Se enviará una copia JPEG sin EXIF a OpenAI. La API puede generar cargos. La app no guarda tu clave. Este modo no ejecuta los scripts de mapas.").setView(e).setPositiveButton("Enviar",(d,w)->{
   String key=e.getText().toString().trim();e.setText("");
   if(key.isEmpty()){toast("Ingresá tu clave de API.");return;}
   byte[] data=jpg;int ticket=version;
   LinearLayout box=results;box.removeAllViews();label(box,"Comparando pistas…",16,mint);
   new Thread(()->{
    try{
     JSONObject r=Vision.analyze(data,key);List<Board> places=Board.rank(r.getJSONArray("candidatos"));
     String code=r.optString("prefijo","");String name=country(code);
     runOnUiThread(()->{
      if(version!=ticket)return;box.removeAllViews();
      label(box,"Hipótesis sin verificar",21,mint);label(box,r.optString("resumen","Sin conclusión"),16,white);
      if(!name.isEmpty())label(box,"Prefijo "+code+" · "+name,16,mint);
      for(Board b:places){label(box,b.place,20,white);label(box,b.notes,16,muted);map(box,b.place);}
      scroll.smoothScrollTo(0,box.getTop());
     });
    }catch(Exception err){
     String detail="HTTP 401".equals(err.getMessage())?"Revisá la clave.":"HTTP 429".equals(err.getMessage())?"Revisá la cuota de la API.":"Revisá la conexión y el acceso al modelo.";
     runOnUiThread(()->{box.removeAllViews();label(box,"No se pudo analizar. "+detail,16,white);});
    }
   }).start();
  }).setNegativeButton("Cancelar",null).show();
 }
}
