#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;
struct V {
  float x, y, z;
  V operator+(V b) const { return {x + b.x, y + b.y, z + b.z}; }
  V operator-(V b) const { return {x - b.x, y - b.y, z - b.z}; }
  V operator*(float f) const { return {x * f, y * f, z * f}; }
  float dot(V b) const { return x * b.x + y * b.y + z * b.z; }
};
struct P {
  float x, y, z;
};
const int W = 720, H = 1280;
float Z[W * H];
unsigned char *pixels;
void tri(P a, P b, P c, const unsigned char *rgb) {
  if (a.y > b.y)
    swap(a, b);
  if (b.y > c.y)
    swap(b, c);
  if (a.y > b.y)
    swap(a, b);
  float det = (b.x - a.x) * (c.y - a.y) - (c.x - a.x) * (b.y - a.y);
  if (abs(det) < .001)
    return;
  float dx = ((b.z - a.z) * (c.y - a.y) - (c.z - a.z) * (b.y - a.y)) / det;
  float dy = ((c.z - a.z) * (b.x - a.x) - (b.z - a.z) * (c.x - a.x)) / det;
  for (int y = max(0, (int)ceil(a.y)); y < min(H, (int)ceil(c.y)); y++) {
    float l = a.x + (c.x - a.x) * (y - a.y) / (c.y - a.y);
    float r = y < b.y ? a.x + (b.x - a.x) * (y - a.y) / (b.y - a.y)
                      : b.x + (c.x - b.x) * (y - b.y) / (c.y - b.y);
    if (l > r)
      swap(l, r);
    int x = max(0, (int)ceil(l)), end = min(W, (int)ceil(r));
    float z = a.z + dx * (x - a.x) + dy * (y - a.y);
    for (int i = y * W + x; x < end; x++, i++, z += dx)
      if (z > Z[i]) {
        Z[i] = z;
        pixels[3 * i] = rgb[0];
        pixels[3 * i + 1] = rgb[1];
        pixels[3 * i + 2] = rgb[2];
      }
  }
}
extern "C" void draw(unsigned char *im, float *data, int n, V *cam, float focal,
                     V *fog) {
  pixels = im;
  fill(Z, Z + W * H, 0.f);
  for (int i = 0; i < n; i++, data += 15) {
    V *v = (V *)data;
    V d = v[0] - cam[0];
    P p[8];
    bool ok = true;
    for (int j = 0; j < 8; j++) {
      V q = d + v[1] * (j & 1 ? 1 : -1) + v[2] * (j & 2 ? 1 : -1) +
            v[3] * (j & 4 ? 1 : -1);
      float depth = q.dot(cam[3]);
      if (depth < .05) {
        ok = false;
        break;
      }
      p[j] = {360 + focal * q.dot(cam[1]) / depth,
              640 - focal * q.dot(cam[2]) / depth, 1 / depth};
    }
    if (!ok)
      continue;
    float haze = fog->x < 0 ? 0 : clamp((v[0].y - 2) * .025f, 0.f, .69f);
    for (int k = 0; k < 3; k++) {
      V a = v[k + 1];
      int j = d.dot(a) < 0 ? (1 << k) : 0;
      V norm = a * ((j ? 1 : -1) / sqrtf(a.dot(a) + 1e-15f));
      float f = .68f - .28f * norm.y + .37f * norm.z - .23f * norm.x;
      if (norm.z > .8)
        f = 1.23;
      if (fog->x < 0)
        f = norm.dot(cam[3]) < -.85 ? 1.055 : .56;
      V rgb = v[4] * (f * (1 - haze)) + *fog * haze;
      if (fog->x > 0) {
        V L = cam[4] - v[0];
        float rr = L.dot(L);
        float light = max(0.f, norm.dot(L)) / sqrtf(.12f + rr);
        rgb = rgb + V{89, 49, 11} * ((.32f + light) / (.63f + rr * 1.88f)) +
              V{7, 9, 26} * (max(0.f, norm.z) * .48f);
      }
      unsigned char col[3] = {
          (unsigned char)clamp(rgb.x, 0.f, 255.f),
          (unsigned char)clamp(rgb.y, 0.f, 255.f),
          (unsigned char)clamp(rgb.z + max(0.f, 1 - f) * 16, 0.f, 255.f)};
      int u = 1 << ((k + 1) % 3), w = 1 << ((k + 2) % 3);
      tri(p[j], p[j + u], p[j + w + u], col);
      tri(p[j], p[j + w + u], p[j + w], col);
    }
  }
}
