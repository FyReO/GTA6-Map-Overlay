// Run in the browser console on https://mapgenie.io/grand-theft-auto-6/maps/leonida
// Before running: in the left sidebar, expand every section so all category icons are on the page.
// Downloads two files: "extras.json" (every location) and "categories.json" (names, groups, icons).
(async () => {
  const SKIP = /heat\s*-?\s*map/i;
  const ICON_SIZE = 64;

  const asArr = (v) => (Array.isArray(v) ? v : v && typeof v === "object" ? Object.values(v) : []);
  const md = window.mapData || {};
  const locs = asArr(md.locations);

  const groups = new Map();
  const cats = new Map();
  const addGroup = (g) => {
    if (g && g.id != null && g.title && !groups.has(g.id)) groups.set(g.id, { title: g.title, order: groups.size });
  };
  const addCat = (c, g) => {
    if (!c || c.id == null || !c.title) return;
    if (!cats.has(c.id)) cats.set(c.id, { ...c, group_id: c.group_id ?? (g && g.id), _order: cats.size });
  };
  for (const k of ["groups", "category_groups", "categoryGroups"]) {
    asArr(md[k]).forEach((g) => { addGroup(g); asArr(g && g.categories).forEach((c) => addCat(c, g)); });
  }
  asArr(md.categories).forEach((c) => { addCat(c); if (c && c.group) addGroup(c.group); });
  locs.forEach((l) => addCat(l.category));

  const counts = new Map();
  locs.forEach((l) => counts.set(l.category_id, (counts.get(l.category_id) || 0) + 1));

  const groupTitle = (c) => (groups.get(c.group_id) || {}).title || (c.group && c.group.title) || "Other";
  const chosen = new Map();
  for (const c of cats.values()) {
    if (SKIP.test(c.title) || SKIP.test(groupTitle(c))) continue;
    if (!counts.get(c.id)) continue;
    chosen.set(c.id, c);
  }

  const clean = (s) => (s || "")
    .replace(/\[([^\]]*)\]\([^)]*\)/g, "$1")
    .replace(/\*\*|__/g, "")
    .replace(/\s+/g, " ").trim();

  const toPng = (source, w, h) => {
    const canvas = document.createElement("canvas");
    canvas.width = canvas.height = ICON_SIZE;
    const ctx = canvas.getContext("2d");
    const r = Math.min(ICON_SIZE / w, ICON_SIZE / h);
    ctx.drawImage(source, (ICON_SIZE - w * r) / 2, (ICON_SIZE - h * r) / 2, w * r, h * r);
    return canvas.toDataURL("image/png");
  };

  const loadImage = (src) => new Promise((resolve, reject) => {
    const img = new Image();
    img.crossOrigin = "anonymous";
    img.onload = () => resolve(img);
    img.onerror = reject;
    img.src = src;
  });

  const rasterise = async (el) => {
    try {
      if (el.tagName.toLowerCase() === "svg") {
        const xml = new XMLSerializer().serializeToString(el);
        const img = await loadImage("data:image/svg+xml;charset=utf-8," + encodeURIComponent(xml));
        return toPng(img, img.naturalWidth || ICON_SIZE, img.naturalHeight || ICON_SIZE);
      }
      const src = el.currentSrc || el.src;
      try {
        const img = await loadImage(src);
        return toPng(img, img.naturalWidth || ICON_SIZE, img.naturalHeight || ICON_SIZE);
      } catch (e) {
        const blob = await (await fetch(src)).blob();
        const bmp = await createImageBitmap(blob);
        return toPng(bmp, bmp.width, bmp.height);
      }
    } catch (e) {
      return null;
    }
  };

  const resources = performance.getEntriesByType("resource").map((r) => r.name);
  const abs = (u) => new URL(u, location.href).href;

  const textMatch = (c) => {
    const want = c.title.trim().toLowerCase();
    const hits = [];
    for (const el of document.querySelectorAll("li, div, span, a, label, button, p")) {
      if (el.children.length > 4) continue;
      if ((el.textContent || "").trim().toLowerCase() === want) hits.push(el);
    }
    return hits;
  };

  const bgUrl = (el) => {
    for (const pseudo of [null, "::before", "::after"]) {
      const bg = getComputedStyle(el, pseudo).backgroundImage || "";
      const m = bg.match(/url\(["']?([^"')]+)["']?\)/);
      if (m && !m[1].startsWith("data:image/svg") ) return abs(m[1]);
      if (m) return m[1];
    }
    return null;
  };

  const findInDom = (c) => {
    const sel = [`[data-category-id="${c.id}"]`, `[data-id="${c.id}"]`, `#category-${c.id}`, `#category_${c.id}`];
    const roots = [];
    for (const s of sel) document.querySelectorAll(s).forEach((n) => roots.push(n));
    textMatch(c).forEach((n) => {
      let p = n;
      for (let i = 0; i < 4 && p; i++, p = p.parentElement) roots.push(p);
    });
    for (const root of roots) {
      const el = root.matches("img, svg") ? root : root.querySelector("img, svg");
      if (el) return { el };
      for (const n of [root, ...root.querySelectorAll("*")]) {
        const u = bgUrl(n);
        if (u) return { url: u };
      }
    }
    return null;
  };

  const findSymbol = (c) => {
    if (!c.icon) return null;
    const sym = document.getElementById(c.icon) || document.querySelector(`symbol[id$="${c.icon}"]`);
    if (!sym || sym.tagName.toLowerCase() !== "symbol") return null;
    const vb = sym.getAttribute("viewBox") || "0 0 64 64";
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("xmlns", "http://www.w3.org/2000/svg");
    svg.setAttribute("viewBox", vb);
    svg.setAttribute("width", ICON_SIZE);
    svg.setAttribute("height", ICON_SIZE);
    svg.innerHTML = sym.innerHTML;
    return svg;
  };

  const fromResources = (c) => {
    if (!c.icon) return null;
    const re = new RegExp(`(^|[/_.-])${c.icon.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}\\.(png|svg|webp|jpg)(\\?|$)`, "i");
    return resources.find((u) => re.test(u)) || null;
  };

  const probe = async (c) => {
    if (!c.icon) return null;
    const bases = ["/images/icons/", "/images/markers/", "/images/marker-icons/", "/icons/", "/images/categories/",
                   "/assets/icons/", "/images/map-icons/"];
    for (const b of bases) {
      for (const ext of ["png", "svg", "webp"]) {
        const url = abs(`${b}${c.icon}.${ext}`);
        try { await loadImage(url); return url; } catch (e) { /* try next */ }
      }
    }
    return null;
  };

  const urlFields = (c) => {
    const out = [];
    for (const [k, v] of Object.entries(c)) {
      if (typeof v !== "string" || !v) continue;
      if (/icon|image|marker|logo/i.test(k) && (/^(https?:)?\/\//.test(v) || /^\//.test(v) || /\.(png|svg|webp|jpg)/i.test(v))) {
        out.push(abs(v));
      }
    }
    return out;
  };

  const capture = async (c) => {
    const hit = findInDom(c);
    if (hit && hit.el) {
      const data = await rasterise(hit.el);
      if (data) return { data };
      if (hit.el.tagName.toLowerCase() === "img") return { url: hit.el.currentSrc || hit.el.src };
    }
    if (hit && hit.url) {
      try { return { data: await rasterise(await loadImage(hit.url)) }; } catch (e) { return { url: hit.url }; }
    }
    const sym = findSymbol(c);
    if (sym) {
      const data = await rasterise(sym);
      if (data) return { data };
    }
    const res = fromResources(c) || urlFields(c)[0] || (await probe(c));
    if (res) {
      try { return { data: await rasterise(await loadImage(res)) }; } catch (e) { return { url: res }; }
    }
    return {};
  };

  const categories = [];
  let withData = 0, withUrl = 0, without = [];
  for (const c of [...chosen.values()].sort((a, b) => a._order - b._order)) {
    const entry = {
      id: c.id,
      title: c.title,
      group: groupTitle(c),
      group_order: (groups.get(c.group_id) || { order: 999 }).order,
      order: c._order,
      markers: counts.get(c.id) || 0,
      color: /^[0-9a-f]{6}$/i.test(c.color || "") ? "#" + c.color : null,
      icon_name: c.icon || null,
      icon_data: null,
      icon_url: null,
    };
    const got = await capture(c);
    entry.icon_data = got.data || null;
    entry.icon_url = got.url || null;
    if (entry.icon_data) withData++; else if (entry.icon_url) withUrl++; else without.push(c.title);
    categories.push(entry);
  }

  const out = [];
  for (const l of locs) {
    const c = chosen.get(l.category_id);
    if (!c) continue;
    out.push({
      id: l.id,
      group: groupTitle(c),
      set: c.title,
      title: l.title || c.title,
      lat: l.latitude,
      lng: l.longitude,
      description: clean(l.description),
      images: (l.media || []).filter((m) => m && m.type === "image" && m.url)
                             .sort((a, b) => (a.order || 0) - (b.order || 0)).map((m) => m.url),
    });
  }

  const byGroup = new Map();
  categories.forEach((c) => byGroup.set(c.group, (byGroup.get(c.group) || 0) + c.markers));
  console.log(`Exporting ${out.length} markers in ${categories.length} categories and ${byGroup.size} groups:\n` +
    [...byGroup].map(([g, n]) => `  ${g}: ${n}`).join("\n"));
  console.log(`Icons: ${withData} captured, ${withUrl} by link, ${without.length} missing`);
  if (without.length) {
    console.warn("No icon found for: " + without.join(", "));
    const sample = [...chosen.values()][0];
    console.log("First category on the site:", JSON.stringify(sample));
    console.log("Icon-looking files the page loaded (send these if icons are missing):\n" +
      resources.filter((u) => /icon|marker|sprite|\.svg/i.test(u)).slice(0, 25).join("\n"));
    console.log("Sidebar sample HTML:", (textMatch(sample)[0] || {}).outerHTML ? textMatch(sample)[0].parentElement.outerHTML.slice(0, 600) : "no element with the category's name found");
  }

  const save = (name, data) => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([JSON.stringify(data)], { type: "application/json" }));
    a.download = name;
    a.click();
  };
  save("extras.json", out);
  setTimeout(() => save("categories.json", categories), 600);
})();
