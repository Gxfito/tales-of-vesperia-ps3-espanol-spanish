// Tales of Vesperia PS3 (BLJS10053) - parche al español latino.
using System; using System.Collections.Generic; using System.IO; using System.IO.Compression; using System.Security.Cryptography; using System.Text;

namespace VesperiaEs;

class Fallo : Exception { public Fallo(string m) : base(m) { } }

// LZMA1 sin cabecera ni marca de fin, con diccionario = salida (bloques de 64 KB)
class Lzma {
    byte[] e; int p, fin; uint rango, cod;
    uint Bit(ushort[] t, int i) {
        uint q = (rango >> 11) * t[i], r;
        if (cod < q) { rango = q; t[i] += (ushort)((2048 - t[i]) >> 5); r = 0; } else { rango -= q; cod -= q; t[i] -= (ushort)(t[i] >> 5); r = 1; }
        if (rango < 1 << 24) { rango <<= 8; cod = cod << 8 | Leer(); } return r;
    }
    byte Leer() { if (p >= fin) { p++; return 0; } return e[p++]; }
    int Arbol(ushort[] t, int b, int n) { int m = 1; for (int i = 0; i < n; i++) m = m << 1 | (int)Bit(t, b + m); return m - (1 << n); }
    int Inverso(ushort[] t, int b, int n) { int m = 1, s = 0; for (int i = 0; i < n; i++) { int x = (int)Bit(t, b + m); m = m << 1 | x; s |= x << i; } return s; }
    static ushort[] T(int n) { var t = new ushort[n]; for (int i = 0; i < n; i++) t[i] = 1024; return t; }
    class Largo { public ushort[] c = T(2), b = T(16 * 8), m = T(16 * 8), a = T(256); }
    int LeerLargo(Largo l, int ps) { if (Bit(l.c, 0) == 0) return Arbol(l.b, ps * 8, 3); if (Bit(l.c, 1) == 0) return 8 + Arbol(l.m, ps * 8, 3); return 16 + Arbol(l.a, 0, 8); }
    public static byte[] Abrir(byte[] ent, int pos, int tam, int props, int sal) { return new Lzma().Hacer(ent, pos, tam, props, sal); }
    byte[] Hacer(byte[] ent, int pos, int tam, int props, int sal) {
        e = ent; p = pos + 1; fin = pos + tam; rango = 0xFFFFFFFF; cod = 0; for (int i = 0; i < 4; i++) cod = cod << 8 | Leer();
        int lc = props % 9, lp = props / 9 % 5, pb = props / 45, est = 0, r0 = 0, r1 = 0, r2 = 0, r3 = 0, o = 0; var d = new byte[sal];
        ushort[] lit = T(0x300 << (lc + lp)), esM = T(192), rep = T(12), g0 = T(12), g1 = T(12), g2 = T(12), r0l = T(192), ran = T(256), esp = T(128), ali = T(16); Largo L = new Largo(), R = new Largo();
        while (o < sal) {
            int ps = o & ((1 << pb) - 1);
            if (Bit(esM, est * 16 + ps) == 0) {
                int prev = o > 0 ? d[o - 1] : 0, b = 0x300 * (((o & ((1 << lp) - 1)) << lc) + (prev >> (8 - lc))), s = 1;
                if (est >= 7) { int m = d[o - r0 - 1]; do { int mb = m >> 7 & 1; m <<= 1; int x = (int)Bit(lit, b + (1 + mb << 8) + s); s = s << 1 | x; if (x != mb) break; } while (s < 256); }
                while (s < 256) s = s << 1 | (int)Bit(lit, b + s);
                d[o++] = (byte)s; est = est < 4 ? 0 : est < 10 ? est - 3 : est - 6; continue;
            }
            int len;
            if (Bit(rep, est) == 0) {
                r3 = r2; r2 = r1; r1 = r0; len = LeerLargo(L, ps); est = est < 7 ? 7 : 10; int q = Arbol(ran, Math.Min(len, 3) * 64, 6); r0 = q;
                if (q >= 4) {
                    int n = (q >> 1) - 1; r0 = (2 | q & 1) << n;
                    if (q < 14) r0 += Inverso(esp, r0 - q, n);
                    else { int v = 0; for (int i = 0; i < n - 4; i++) { rango >>= 1; v <<= 1; if (cod >= rango) { cod -= rango; v |= 1; } if (rango < 1 << 24) { rango <<= 8; cod = cod << 8 | Leer(); } } r0 += (v << 4) + Inverso(ali, 0, 4); }
                }
            } else {
                if (Bit(g0, est) == 0) { if (Bit(r0l, est * 16 + ps) == 0) { if (r0 >= o || r0 < 0) throw new Fallo("skit dañado"); est = est < 7 ? 9 : 11; d[o] = d[o - r0 - 1]; o++; continue; } }
                else { int x; if (Bit(g1, est) == 0) x = r1; else { if (Bit(g2, est) == 0) x = r2; else { x = r3; r3 = r2; } r2 = r1; } r1 = r0; r0 = x; }
                len = LeerLargo(R, ps); est = est < 7 ? 8 : 11;
            }
            len += 2; if (r0 >= o || r0 < 0 || o + len > sal) throw new Fallo("skit dañado");
            for (int i = 0; i < len; i++, o++) d[o] = d[o - r0 - 1];
        }
        if (p > fin) throw new Fallo("skit dañado"); return d;
    }
}

static class B {
    public static uint BE(byte[] d, int p) { return (uint)(d[p] << 24 | d[p + 1] << 16 | d[p + 2] << 8 | d[p + 3]); }
    public static void BE(byte[] d, int p, long v) { d[p] = (byte)(v >> 24); d[p + 1] = (byte)(v >> 16); d[p + 2] = (byte)(v >> 8); d[p + 3] = (byte)v; }
    public static void LE(byte[] d, int p, int v) { d[p] = (byte)v; d[p + 1] = (byte)(v >> 8); d[p + 2] = (byte)(v >> 16); d[p + 3] = (byte)(v >> 24); }
    public static bool Igual(byte[] a, byte[] b) { if (a.Length != b.Length) return false; for (int i = 0; i < a.Length; i++) if (a[i] != b[i]) return false; return true; }
    public static long Sube(long n, int a) { return (n + a - 1) / a * a; }
    public static byte[] Leer(Stream f, long n) { var b = new byte[n]; int k = 0; while (k < n) { int r = f.Read(b, k, (int)n - k); if (r <= 0) throw new Fallo("archivo incompleto"); k += r; } return b; }
}

class Tlzc {
    public const int BL = 0x10000; public byte[] r; public int n, nb; public int[] tam, pos;
    public Tlzc(byte[] d) {
        if (d.Length < 0x20 || d[0] != 'T' || d[1] != 'L' || d[2] != 'Z' || d[3] != 'C' || d[5] != 4) throw new Fallo("formato de skit desconocido");
        r = d; n = BitConverter.ToInt32(d, 12); nb = (n + BL - 1) / BL; tam = new int[nb]; pos = new int[nb]; int p = 0x1D + 2 * nb;
        for (int i = 0; i < nb; i++) { tam[i] = BitConverter.ToUInt16(d, 0x1D + 2 * i); pos[i] = p; p += tam[i] == 0 ? Largo(i) : tam[i]; }
    }
    public int Largo(int i) { return Math.Min(BL, n - i * BL); }
    public byte[] Crudo(int i) { var o = new byte[tam[i] == 0 ? Largo(i) : tam[i]]; Buffer.BlockCopy(r, pos[i], o, 0, o.Length); return o; }
    public byte[] Bloque(int i) { return tam[i] == 0 ? Crudo(i) : Lzma.Abrir(r, pos[i], tam[i], r[0x18], Largo(i)); }
    public byte[] Leer(long a, long z) {
        z = Math.Min(z, n); var o = new byte[Math.Max(0, z - a)];
        for (long k = a / BL; k * BL < z; k++) { var b = Bloque((int)k); long x = Math.Max(a, k * BL), y = Math.Min(z, k * BL + b.Length); Buffer.BlockCopy(b, (int)(x - k * BL), o, (int)(x - a), (int)(y - x)); }
        return o;
    }
}

class Subs {
    public byte[] c, d; public int n, hs, es, i; public long[] a, h, s;
    public Subs(Tlzc t) {
        c = t.Leer(0, 0x200); n = (int)B.BE(c, 4); hs = (int)B.BE(c, 8); es = c[0x10] << 8 | c[0x11];
        if (c[0] != 'F' || c[1] != 'P' || c[2] != 'S' || c[3] != '4' || c[0x16] == 0xFF || hs + (long)n * es > 0x200) throw new Fallo("formato de skit desconocido");
        a = new long[n]; h = new long[n]; s = new long[n]; for (int k = 0; k < n; k++) { a[k] = B.BE(c, hs + k * es); h[k] = B.BE(c, hs + k * es + 4); s[k] = B.BE(c, hs + k * es + 8); }
        for (i = 0; i < n; i++) if (s[i] > 0x20 && s[i] < 0x10000) { d = t.Leer(a[i], a[i] + s[i]); if (d.Length > 16 && Encoding.ASCII.GetString(d, 0, 7) == "TO8CHTX") return; }
        throw new Fallo("skit sin subtítulos");
    }
}

class Indice {
    public byte[] pre; public int hs, es, n; public string[] nom; public long[] a, s;
    public Indice(Stream f) {
        var c = B.Leer(f, 0x1C); if (c[0] != 'F' || c[1] != 'P' || c[2] != 'S' || c[3] != '4') throw new Fallo("chat.svo no es válido");
        n = (int)B.BE(c, 4) - 1; hs = (int)B.BE(c, 8); es = c[0x10] << 8 | c[0x11]; f.Position = 0; pre = B.Leer(f, B.BE(c, 12)); nom = new string[n]; a = new long[n]; s = new long[n];
        for (int i = 0; i < n; i++) { int p = hs + i * es; a[i] = B.BE(pre, p); s[i] = B.BE(pre, p + 8); nom[i] = Encoding.ASCII.GetString(pre, p + 12, 32).Split('\0')[0]; }
    }
}

class Parche {
    const string RESP = "_RESPALDO_ESPANOL"; const long NUEVO = -1; readonly Action<string> di; readonly Action<int> av; long hecho, total;
    public Parche(Action<string> d, Action<int> a) { di = d; av = a; }
    void Avance(long n) { hecho += n; if (total > 0) av((int)Math.Min(1000, hecho * 1000 / total)); }
    static string Hex(byte[] h) { return BitConverter.ToString(h).Replace("-", "").ToLowerInvariant(); }
    string Md5(string p) { using (var m = MD5.Create()) using (var f = File.OpenRead(p)) { var b = new byte[1 << 20]; int k; while ((k = f.Read(b, 0, b.Length)) > 0) { m.TransformBlock(b, 0, k, null, 0); Avance(k); } m.TransformFinalBlock(b, 0, 0); return Hex(m.Hash); } }
    static string Buscar(string c) {
        c = Path.GetFullPath(c.Trim().Trim('"'));
        foreach (var r in new[] { "", "USRDIR", "PS3_GAME/USRDIR" }) { var p = Path.TrimEndingDirectorySeparator(Path.Combine(c, r)); if (File.Exists(Path.Combine(p, "chat.svo")) || File.Exists(Path.Combine(p, "map.svo"))) return p; }
        throw new Fallo("No encuentro el juego en esa carpeta. Elige la que contiene PS3_GAME.");
    }
    static string Raiz(string u) { var p = Path.GetDirectoryName(u); return Path.GetFileName(p).ToUpperInvariant() == "PS3_GAME" ? Path.GetDirectoryName(p) : p; }
    /// <summary>PARAM.SFO está en PS3_GAME; los demás archivos, en USRDIR.</summary>
    static string Sitio(string u, string n) { return Path.Combine(n.StartsWith("PARAM.SFO") ? Path.GetDirectoryName(u) : u, n); }
    /// <summary>Copia de PARAM.SFO con el nombre del juego en letras latinas; lo demás queda igual.</summary>
    static byte[] Titulo(byte[] r) {
        var d = (byte[])r.Clone(); var t = Encoding.UTF8.GetBytes("Tales of Vesperia\0");
        if (d.Length < 20 || d[0] != 0 || d[1] != 'P' || d[2] != 'S' || d[3] != 'F') throw new Fallo("PARAM.SFO no es válido");
        int claves = BitConverter.ToInt32(d, 8), datos = BitConverter.ToInt32(d, 12), n = BitConverter.ToInt32(d, 16);
        for (int i = 0; i < n; i++) {
            int e = 20 + 16 * i, k = claves + BitConverter.ToUInt16(d, e), max = BitConverter.ToInt32(d, e + 8), p = datos + BitConverter.ToInt32(d, e + 12);
            if (Encoding.ASCII.GetString(d, k, 6) != "TITLE\0") continue;
            if (max < t.Length) break; Array.Clear(d, p, max); t.CopyTo(d, p); B.LE(d, e + 4, t.Length); return d;
        }
        throw new Fallo("PARAM.SFO no tiene el nombre del juego");
    }
    static byte[] Entrada(ZipArchive z, string n) { var e = z.GetEntry(n); if (e == null) throw new Fallo("parche_es.dat está dañado"); using (var s = e.Open()) return B.Leer(s, e.Length); }
    void Delta(ZipArchive z, string n, string viejo, string nuevo, string suma) {
        var ops = Entrada(z, n + ".ops"); var b = new byte[1 << 20];
        using (var m = MD5.Create()) using (var dat = z.GetEntry(n + ".dat").Open()) using (var a = new FileStream(viejo, FileMode.Open, FileAccess.Read, FileShare.Read, 1 << 16)) using (var o = new FileStream(nuevo, FileMode.Create, FileAccess.Write, FileShare.None, 1 << 20)) {
            int c = BitConverter.ToInt32(ops, 0);
            for (int k = 0; k < c; k++) {
                long org = BitConverter.ToInt64(ops, 4 + 16 * k), l = BitConverter.ToInt64(ops, 12 + 16 * k); Stream f = dat; if (org != NUEVO) { f = a; if (a.Position != org) a.Seek(org, SeekOrigin.Begin); }
                while (l > 0) { int r = f.Read(b, 0, (int)Math.Min(l, b.Length)); if (r <= 0) throw new Fallo(n + ": faltan datos en el parche"); m.TransformBlock(b, 0, r, null, 0); o.Write(b, 0, r); l -= r; Avance(r); }
            }
            m.TransformFinalBlock(b, 0, 0); if (Hex(m.Hash) != suma) throw new Fallo(n + ": el resultado no es el esperado");
        }
    }
    static byte[] Skit(byte[] r, byte[] nuevo) {
        var t = new Tlzc(r); var q = new Subs(t); if (B.Igual(q.d, nuevo)) return r;
        for (int k = 12; k < 16; k++) if (q.d[k] != nuevo[k]) throw new Fallo("los subtítulos no corresponden a este skit");
        long a = q.a[q.i], hueco = q.h[q.i], h2 = Math.Max(hueco, B.Sube(nuevo.Length, 0x80)), dif = h2 - hueco; int e = q.hs + q.i * q.es; B.BE(q.c, e, a); B.BE(q.c, e + 4, h2); B.BE(q.c, e + 8, nuevo.Length);
        if (dif > 0) for (int k = 0; k < q.n; k++) if (k != q.i && q.a[k] > a) B.BE(q.c, q.hs + k * q.es, q.a[k] + dif);
        int BL = Tlzc.BL, n2 = (int)(t.n + dif), nb = (n2 + BL - 1) / BL, p0 = (int)(a / BL), fin = dif > 0 ? nb : (int)((a + h2 + BL - 1) / BL); long ini = (long)p0 * BL;
        byte[] antes = t.Leer(ini, a), des = t.Leer(a + hueco, dif > 0 ? t.n : Math.Min((long)fin * BL, t.n)); var zona = new byte[antes.Length + h2 + des.Length];
        Buffer.BlockCopy(antes, 0, zona, 0, antes.Length); Buffer.BlockCopy(nuevo, 0, zona, antes.Length, nuevo.Length); Buffer.BlockCopy(des, 0, zona, antes.Length + (int)h2, des.Length);
        var tam = new int[nb]; var cu = new List<byte[]>(); int tot = 5 + 2 * nb;
        for (int k = 0; k < nb; k++) {
            byte[] b = null; int s = 0;
            if (k >= p0 && k < fin) { int x = (k - p0) * BL; b = new byte[Math.Min(BL, zona.Length - x)]; Buffer.BlockCopy(zona, x, b, 0, b.Length); }
            if (k == 0) { if (b == null) b = t.Bloque(0); Buffer.BlockCopy(q.c, 0, b, 0, q.c.Length); }
            if (b == null) { b = t.Crudo(k); s = t.tam[k]; }
            tam[k] = s; cu.Add(b); tot += b.Length;
        }
        var o = new byte[0x18 + tot]; Buffer.BlockCopy(r, 0, o, 0, 0x1D); B.LE(o, 8, o.Length); B.LE(o, 12, n2); int p = 0x1D; foreach (int s in tam) { o[p++] = (byte)s; o[p++] = (byte)(s >> 8); } foreach (var b in cu) { Buffer.BlockCopy(b, 0, o, p, b.Length); p += b.Length; }
        if (!B.Igual(new Subs(new Tlzc(o)).d, nuevo)) throw new Fallo("comprobación del skit fallida"); return o;
    }
    static Dictionary<string, byte[]> LeerSkits(ZipArchive z) {
        var b = Entrada(z, "skits.bin"); var o = new Dictionary<string, byte[]>(); int p = 4;
        for (int k = BitConverter.ToInt32(b, 0); k > 0; k--) { int l = BitConverter.ToInt32(b, p + 16); var d = new byte[l]; Buffer.BlockCopy(b, p + 20, d, 0, l); o[Encoding.ASCII.GetString(b, p, 16).TrimEnd('\0')] = d; p += 20 + l; } return o;
    }
    static bool SkitsListos(string p, Dictionary<string, byte[]> S) {
        using (var f = File.OpenRead(p)) {
            var x = new Indice(f); int c = 0; foreach (var n in x.nom) if (S.ContainsKey(n)) c++; if (c != S.Count) throw new Fallo("chat.svo no tiene todos los skits: no es el de este juego");
            for (int i = 0; i < x.n; i++) if (S.ContainsKey(x.nom[i])) { f.Position = x.a[i]; if (!B.Igual(new Subs(new Tlzc(B.Leer(f, x.s[i]))).d, S[x.nom[i]])) return false; }
        } return true;
    }
    void Skits(string viejo, string nuevo, Dictionary<string, byte[]> S) {
        using (var f = File.OpenRead(viejo)) using (var o = new FileStream(nuevo, FileMode.Create, FileAccess.Write, FileShare.None, 1 << 20)) {
            var x = new Indice(f); o.Write(x.pre, 0, x.pre.Length); long p = x.pre.Length;
            for (int i = 0; i < x.n; i++) {
                f.Position = x.a[i]; var d = B.Leer(f, x.s[i]); Avance(d.Length); if (S.ContainsKey(x.nom[i])) d = Skit(d, S[x.nom[i]]);
                long h = B.Sube(d.Length, 0x800); int e = x.hs + i * x.es; B.BE(x.pre, e, p); B.BE(x.pre, e + 4, h); B.BE(x.pre, e + 8, d.Length); o.Write(d, 0, d.Length); o.Write(new byte[h - d.Length], 0, (int)(h - d.Length)); p += h;
            }
            B.BE(x.pre, x.hs + x.n * x.es, p); o.Position = 0; o.Write(x.pre, 0, x.pre.Length);
        }
    }
    /// <summary>El doblaje cambia la animación de cada skit y el tamaño de la voz: si no coinciden con el respaldo, se instaló después.</summary>
    static bool MismasVoces(string p, string respaldo) {
        using (var f = File.OpenRead(p)) using (var g = File.OpenRead(respaldo)) {
            var x = new Indice(f); var y = new Indice(g); if (x.n != y.n) return false;
            for (int i = 0; i < x.n; i++) if (x.nom[i].StartsWith("VC") && x.nom[i].EndsWith("J.DAT")) {
                f.Position = x.a[i]; g.Position = y.a[i]; Tlzc t = new Tlzc(B.Leer(f, x.s[i])), v = new Tlzc(B.Leer(g, y.s[i])); Subs q = new Subs(t), w = new Subs(v); if (q.n != w.n) return false;
                for (int k = 0; k < q.n; k++) if (k != q.i && q.s[k] != w.s[k]) return false; if (!B.Igual(t.Leer(q.a[0], q.a[0] + q.s[0]), v.Leer(w.a[0], w.a[0] + w.s[0]))) return false;
            }
        } return true;
    }
    static void Guardar(string u, string resp, string n) {
        var d = Path.Combine(resp, n); if (File.Exists(d)) { int k = 1; while (File.Exists(d + ".anterior" + k)) k++; File.Move(d, d + ".anterior" + k); } File.Move(Sitio(u, n), d);
    }
    public void Instalar(string carpeta) {
        string u = Buscar(carpeta), resp = Path.Combine(Raiz(u), RESP), sfo = Path.Combine(Path.GetDirectoryName(u), "PARAM.SFO");
        if (File.Exists(sfo) && !Encoding.ASCII.GetString(File.ReadAllBytes(sfo)).Contains("BLJS10053")) throw new Fallo("Este juego no es BLJS10053 (la versión japonesa de PS3).");
        string dat = Path.Combine(AppContext.BaseDirectory, "parche_es.dat"); if (!File.Exists(dat)) throw new Fallo("Falta parche_es.dat junto al parcheador.\nExtrae el zip completo antes de abrirlo.");
        using (var z = ZipFile.OpenRead(dat)) {
            var L = new List<string[]>(); foreach (var l in Encoding.UTF8.GetString(Entrada(z, "lista.txt")).Split('\n')) if (l.Trim() != "") L.Add(l.Trim().Split(' ')); if (File.Exists(sfo) || File.Exists(Path.Combine(resp, "PARAM.SFO"))) L.Add(new[] { "titulo", "PARAM.SFO" }); var S = LeerSkits(z); var hacer = new List<string[]>(); di("Comprobando los archivos del juego...");
            hecho = 0; total = 0; foreach (var x in L) { var p = Sitio(u, x[1]); if (!File.Exists(p) && File.Exists(Path.Combine(resp, x[1]))) File.Move(Path.Combine(resp, x[1]), p); if (!File.Exists(p)) throw new Fallo("Falta el archivo " + x[1]); if (x[0] != "skits") total += new FileInfo(p).Length; }
            foreach (var x in L) {
                string n = x[1], p = Sitio(u, n); bool listo;
                if (x[0] == "skits") listo = SkitsListos(p, S);
                else if (x[0] == "titulo") { var d = File.ReadAllBytes(p); listo = B.Igual(d, Titulo(d)); }
                else {
                    long t = new FileInfo(p).Length; string m = t == long.Parse(x[x.Length - 2]) || t == long.Parse(x[2]) ? Md5(p) : ""; listo = m == x[x.Length - 1];
                    if (x[0] == "delta" && !listo && m != x[3]) throw new Fallo(n + " no es el original japonés.\nEste parche necesita la versión japonesa sin otros parches de texto (el doblaje sí es compatible).\nNo se ha cambiado nada.");
                }
                di("  " + n.PadRight(13) + " " + (listo ? "ya está en español" : "listo para parchear")); if (!listo) hacer.Add(x);
            }
            if (hacer.Count == 0) { av(1000); di("El juego ya está en español. No hay nada que hacer."); return; }
            long falta = 0; total = 0; hecho = 0; foreach (var x in hacer) { long t = x.Length > 2 ? long.Parse(x[x.Length - 2]) : new FileInfo(Sitio(u, x[1])).Length; total += t; falta += t + (x[0] == "skits" ? 150L << 20 : 0); }
            long libre = long.MaxValue; try { libre = new DriveInfo(u).AvailableFreeSpace; } catch (ArgumentException) { }
            if (libre < falta + (50L << 20)) throw new Fallo(string.Format("Falta espacio en el disco: hacen falta {0:F1} GB y hay {1:F1} GB.", falta / 1e9, libre / 1e9));
            Directory.CreateDirectory(resp);
            try {
                foreach (var x in hacer) {      // primero se crean y comprueban todos; solo después se cambian
                    string n = x[1], p = Sitio(u, n), t = p + ".nuevo"; di("Creando " + n + "...");
                    if (x[0] == "delta") Delta(z, n, p, t, x[x.Length - 1]); else if (x[0] == "skits") Skits(p, t, S); else if (x[0] == "titulo") File.WriteAllBytes(t, Titulo(File.ReadAllBytes(p))); else { File.WriteAllBytes(t, Entrada(z, n)); if (Md5(t) != x[x.Length - 1]) throw new Fallo(n + ": el resultado no es el esperado"); }
                }
                foreach (var x in hacer) { Guardar(u, resp, x[1]); File.Move(Sitio(u, x[1] + ".nuevo"), Sitio(u, x[1])); }
            } finally { foreach (var x in hacer) { var t = Sitio(u, x[1] + ".nuevo"); if (File.Exists(t)) File.Delete(t); } }
        }
        av(1000); di("Listo: el juego está en español.\nLos archivos anteriores están en " + resp);
    }
    public void Restaurar(string carpeta) {
        string u = Buscar(carpeta), resp = Path.Combine(Raiz(u), RESP), chat = Path.Combine(u, "chat.svo"), rc = Path.Combine(resp, "chat.svo"); int c = 0;
        if (File.Exists(rc) && File.Exists(chat) && !MismasVoces(chat, rc)) throw new Fallo("El doblaje se instaló después de este parche.\nQuita primero el doblaje, luego el español, y vuelve a instalar el doblaje.\nNo se ha cambiado nada.");
        if (Directory.Exists(resp)) foreach (var f in Directory.GetFiles(resp)) { var n = Path.GetFileName(f); if (n.Contains(".anterior")) continue; var p = Sitio(u, n); if (File.Exists(p)) File.Delete(p); File.Move(f, p); di("  restaurado " + n); c++; }
        if (c == 0) throw new Fallo("No hay respaldo que restaurar en este juego."); if (Directory.GetFileSystemEntries(resp).Length == 0) Directory.Delete(resp); av(1000); di("Listo: el juego está como antes del parche.");
    }
}
