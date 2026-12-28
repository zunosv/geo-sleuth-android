package sv.zuno.geomovil;
import org.json.*;
import java.util.*;

// Port of Oldcircle geo-sleuth board.py, single level and uniform prior.
class Board {
 String place, notes="";
 double score;
 Board(JSONObject row) throws Exception {
  place=row.getString("lugar").trim();
  JSONArray clues=row.getJSONArray("pistas");
  Set<String> seen=new HashSet<>();
  for(int i=0;i<clues.length();i++){
   JSONObject c=clues.getJSONObject(i);
   String type=c.optString("tipo"), clue=c.getString("detalle").trim();
   if(clue.isEmpty()||!seen.add(clue.toLowerCase(Locale.ROOT))) continue;
   double cap=type.equals("leida")?50:type.equals("observada")?5:3;
   double lr=Math.min(cap,Math.max(1/cap,c.optDouble("peso",1)));
   score+=Math.log(lr);
   notes+=(lr<1?"− ":lr>1?"+ ":"• ")+clue+"\n";
  }
 }
 static List<Board> rank(JSONArray rows)throws Exception{
  List<Board> list=new ArrayList<>();
  for(int i=0;i<rows.length();i++){
   Board b=new Board(rows.getJSONObject(i));
   if(!b.place.isEmpty()&&!b.notes.isEmpty())list.add(b);
  }
  list.sort((a,b)->Double.compare(b.score,a.score));
  return list;
 }
}
