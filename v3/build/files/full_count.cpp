// How every word is written across the files: in small letters, with a capital in the middle of a sentence, all in capitals, and in the lines that name
// who a message is from or to. Only the counts leave this program. full_count WORDS OUT files.bin...
#include <bits/stdc++.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <unistd.h>
using namespace std; typedef unsigned char u8; typedef uint32_t u32;
struct C { u32 n = 0, c = 0, u = 0, h = 0; };
static inline bool al(u8 c){ return (c | 32) >= 'a' && (c | 32) <= 'z'; } static inline bool lo(u8 c){ return c >= 'a' && c <= 'z'; }
int main(int a, char** v){
  unordered_map<string, C> M; M.reserve(1 << 23); vector<string> F(v + 3, v + a); mutex mu; atomic<size_t> nx{0}; 
  auto work = [&]{ unordered_map<string, C> L; L.reserve(1 << 22); for (size_t i; (i = nx++) < F.size();) { int fd = open(F[i].c_str(), O_RDONLY); struct stat st; fstat(fd, &st); if (!st.st_size) { close(fd); continue; } const u8* b = (const u8*)mmap(0, st.st_size, PROT_READ, MAP_PRIVATE, fd, 0), *e = b + st.st_size, *p = b; string w;
      while (p < e) { u32 n = *(u32*)(p + 5); u8 k = p[4]; p += 9; if (k || !n) continue; const u8 *q = p, *z = p + n; p = z;
        while (q < z) { const u8* le = (const u8*)memchr(q, '\n', z - q); if (!le) le = z; const u8* s = q; while (s < le && (*s == ' ' || *s == '"' || *s == '-')) s++; string hd; const u8* t = s; while (t < le && t - s < 9 && (al(*t) || *t == '-')) hd += *t++ | 32; while (t < le && *t == ' ') t++; bool head = t < le && *t == ':' && (hd == "from" || hd == "to" || hd == "cc" || hd == "bcc" || hd == "sender" || hd == "reply-to"); int end = le - s; if (!head && end > 12 && (s[0] | 32) == 'o' && (s[1] | 32) == 'n' && s[2] == ' ') { const u8* r = le; while (r > s && (r[-1] == ' ' || r[-1] == ':')) r--; head = r - s > 8 && !memcmp(r - 5, "wrote", 5); }
          bool prevLow = false; const u8* prevEnd = 0; for (const u8* r = s; r < le;) { if (!al(*r)) { r++; continue; } const u8* x = r; while (r < le && (al(*r) || (*r == '\'' && r + 1 < le && al(r[1])))) r++; int len = r - x; if (len < 2 || len > 24) { prevLow = len == 1 && *x == 'I' ? false : lo(*x); prevEnd = r; continue; } bool l0 = lo(*x), allLow = l0, restLow = true, allUp = !l0; for (int j = 1; j < len; j++) { if (x[j] == '\'') continue; if (lo(x[j])) allUp = false; else { allLow = false; restLow = false; } }
            w.assign((const char*)x, len); for (auto& ch : w) ch |= 32; for (auto& ch : w) if (ch == ('\'' | 32)) ch = '\''; C& o = L[w]; if (head && x > t && !l0) o.h++; else if (allLow) o.n++; else if (allUp) o.u++; else if (!l0 && restLow && prevLow && prevEnd && x - prevEnd == 1 && *prevEnd == ' ') o.c++; prevLow = allLow; prevEnd = r; }
          q = le + 1; } }
      munmap((void*)b, st.st_size); close(fd); }
    lock_guard<mutex> g(mu); for (auto& [w, c] : L) { C& o = M[w]; o.n += c.n; o.c += c.c; o.u += c.u; o.h += c.h; } };
  vector<thread> T; for (int i = 0; i < 2; i++) T.emplace_back(work); for (auto& t : T) t.join();
  unordered_set<string> D; { ifstream f(v[1]); string s; while (getline(f, s)) D.insert(s); } ofstream o(v[2]); size_t kept = 0; for (auto& [w, c] : M) if (c.n + c.c + c.u + c.h >= 3 && (D.count(w) || c.n >= 40 || c.h >= 3)) { o << w << '\t' << c.n << '\t' << c.c << '\t' << c.u << '\t' << c.h << '\t' << D.count(w) << '\n'; kept++; } printf("%zu words seen, %zu kept\n", M.size(), kept); }
