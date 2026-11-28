import { definePlugin } from "millennium";
import { useEffect, useState } from "react";

type StoreGame = {
  id: number;
  name: string;
  tiny_image?: string;
  price?: { final?: number; currency?: string; initial?: number };
};

const panel: React.CSSProperties = {
  padding: "18px",
  color: "var(--text-color, #fff)",
  background: "linear-gradient(135deg, rgba(20,28,42,.98), rgba(12,16,25,.98))",
  minHeight: "420px",
  borderRadius: "10px",
};
const button: React.CSSProperties = {
  border: 0, borderRadius: "6px", padding: "9px 13px",
  color: "white", background: "linear-gradient(90deg,#1677ff,#6855df)",
  cursor: "pointer", fontWeight: 700,
};
const input: React.CSSProperties = {
  flex: 1, minWidth: 0, padding: "11px", borderRadius: "6px",
  border: "1px solid #39465d", background: "#101827", color: "white",
};

function LibraryHub() {
  const [query, setQuery] = useState("");
  const [games, setGames] = useState<StoreGame[]>([]);
  const [busy, setBusy] = useState(false);
  const [status, setStatus] = useState("Search the Steam Store to find games.");
  const [freeOnly, setFreeOnly] = useState(false);

  async function search(term = query) {
    if (!term.trim()) {
      setStatus("Enter a game name to search.");
      return;
    }
    setBusy(true);
    setStatus("Searching the Steam Store…");
    try {
      const url = "https://store.steampowered.com/api/storesearch/?term="
        + encodeURIComponent(term.trim()) + "&l=english&cc=US";
      const response = await fetch(url);
      if (!response.ok) throw new Error("Steam Store search returned " + response.status);
      const data = await response.json();
      const items: StoreGame[] = Array.isArray(data.items) ? data.items : [];
      setGames(items);
      setStatus(items.length ? items.length + " Store results. Choose a game below." : "No matching games found.");
    } catch (error) {
      setGames([]);
      setStatus("Could not search Steam Store. Open the Store page in Steam and try again.");
      console.error("[Steam Studio] Store search failed", error);
    } finally {
      setBusy(false);
    }
  }

  async function openGame(game: StoreGame) {
    setStatus("Checking " + game.name + "…");
    try {
      const url = "https://store.steampowered.com/api/appdetails?appids="
        + game.id + "&filters=basic";
      const response = await fetch(url);
      const result = await response.json();
      const details = result?.[String(game.id)]?.data;
      if (details?.is_free) {
        setStatus("Opening Steam's install flow for " + game.name + ".");
        window.location.href = "steam://install/" + game.id;
      } else {
        setStatus("This game is paid or its free status could not be verified. Opening its Store page.");
        window.location.href = "https://store.steampowered.com/app/" + game.id + "/";
      }
    } catch (error) {
      setStatus("Opening the official Steam Store page.");
      window.location.href = "https://store.steampowered.com/app/" + game.id + "/";
    }
  }

  useEffect(() => {
    search("free to play");
  }, []);

  const shown = freeOnly
    ? games.filter(g => g.price?.final === 0 || g.price === undefined)
    : games;

  return (
    <div style={panel}>
      <div style={{display:"flex",alignItems:"center",gap:"12px",marginBottom:"8px"}}>
        <div style={{fontSize:"26px",fontWeight:900,letterSpacing:"1px"}}>STEAM STUDIO</div>
        <div style={{fontSize:"11px",padding:"4px 8px",borderRadius:"20px",background:"#153b32",color:"#7cf0bd"}}>LIBRARY HUB</div>
      </div>
      <div style={{color:"#aab8cc",marginBottom:"16px"}}>Discover games and open Steam's official install or Store flow.</div>
      <div style={{display:"flex",gap:"8px",marginBottom:"10px"}}>
        <input style={input} value={query} placeholder="Search Steam Store…" onChange={e=>setQuery(e.target.value)} onKeyDown={e=>{if(e.key==="Enter") search();}} />
        <button style={button} disabled={busy} onClick={()=>search()}>{busy ? "Searching…" : "Search"}</button>
      </div>
      <label style={{display:"flex",gap:"8px",alignItems:"center",fontSize:"13px",color:"#c2ccda",marginBottom:"12px"}}>
        <input type="checkbox" checked={freeOnly} onChange={e=>setFreeOnly(e.target.checked)} />
        Show likely free results only
      </label>
      <div style={{fontSize:"12px",color:"#9fb1c8",marginBottom:"12px"}}>{status}</div>
      <div style={{display:"grid",gridTemplateColumns:"repeat(auto-fill,minmax(245px,1fr))",gap:"10px"}}>
        {shown.map(game => (
          <div key={game.id} style={{display:"flex",gap:"10px",alignItems:"center",padding:"10px",background:"#1a2638",border:"1px solid #2a3b54",borderRadius:"8px"}}>
            {game.tiny_image ? <img src={game.tiny_image} style={{width:"92px",height:"43px",objectFit:"cover",borderRadius:"4px"}} /> : null}
            <div style={{minWidth:0,flex:1}}>
              <div style={{fontWeight:700,fontSize:"13px",overflow:"hidden",textOverflow:"ellipsis",whiteSpace:"nowrap"}}>{game.name}</div>
              <div style={{fontSize:"11px",color:"#9fb1c8"}}>Steam AppID: {game.id}</div>
            </div>
            <button style={button} onClick={()=>openGame(game)}>Open</button>
          </div>
        ))}
      </div>
      <div style={{marginTop:"18px",paddingTop:"12px",borderTop:"1px solid #2a3b54",fontSize:"11px",lineHeight:1.5,color:"#8293aa"}}>
        Steam Studio does not grant paid-game ownership or bypass Steam licenses. Free games are installed through Steam's normal flow; paid games open their Store page.
      </div>
    </div>
  );
}

export default definePlugin(() => ({
  title: "Steam Studio Library Hub",
  content: <LibraryHub />,
}));
