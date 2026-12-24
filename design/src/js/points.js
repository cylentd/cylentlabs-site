/* Points: draws the field's dots on the graphics chip, in one call however many there are. The helix's thousands of
   fine grains need it: on a phone-sized page they took 30 ms a frame as canvas circles (2026-12-24). L.points(canvas)
   returns a pen, or null without WebGL2 on a real chip, and field.js then draws circles. The pen: begin(w, h, dpr), style([r, g, b],
   alpha) for the dots that follow, dot(x, y, radius) in page px, end(). */
(() => {
  const L = window.LAB;
  const FLOATS = 4, BYTES = FLOATS * Float32Array.BYTES_PER_ELEMENT; // x, y, radius, then the colour as four bytes
  const COLOUR_AT = 3, OPAQUE = 255; // the colour's place among the four; full alpha
  // A disc's edge is softened over one pixel. One under a pixel wide is drawn a pixel wide and fainter by its area.
  const VS = `#version 300 es
  layout(location=0) in vec3 dot; layout(location=1) in vec4 colour; uniform vec2 screen; uniform float dpr; out vec4 col; out float r;
  void main() {
    float real = dot.z * dpr; r = max(real, 0.5);
    float thin = real / r;
    gl_Position = vec4(dot.xy / screen * 2.0 - 1.0, 0.0, 1.0); gl_Position.y *= -1.0;
    gl_PointSize = 2.0 * r + 1.0; col = vec4(colour.rgb, colour.a * thin * thin);
  }`;
  const FS = `#version 300 es
  precision highp float; in vec4 col; in float r; out vec4 o;
  void main() { float a = col.a * clamp(r + 0.5 - length(gl_PointCoord - 0.5) * (2.0 * r + 1.0), 0.0, 1.0); o = vec4(col.rgb * a, a); }`;

  function program(gl) {
    const prog = gl.createProgram();
    for (const [type, text] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]]) {
      const s = gl.createShader(type);
      gl.shaderSource(s, text); gl.compileShader(s); gl.attachShader(prog, s);
    }
    gl.linkProgram(prog); gl.useProgram(prog);
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.clearColor(0, 0, 0, 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, COLOUR_AT, gl.FLOAT, false, BYTES, 0);
    gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 4, gl.UNSIGNED_BYTE, true, BYTES, COLOUR_AT * Float32Array.BYTES_PER_ELEMENT); // magic-ok: rgba
    return { screen: gl.getUniformLocation(prog, "screen"), dpr: gl.getUniformLocation(prog, "dpr") };
  }

  // Is there a real chip? WebGL imitated in software gains nothing, and Chrome then loses the part of the canvas near a
  // playing video (2026-12-24). Asked on a spare canvas: once the field's own has a WebGL context it can't draw circles.
  const IMITATION = /swiftshader|llvmpipe|softpipe|basic render/i;
  function chip() {
    const gl = document.createElement("canvas").getContext("webgl2"), info = gl && gl.getExtension("WEBGL_debug_renderer_info");
    if (!gl) return false;
    const name = String(gl.getParameter(info ? info.UNMASKED_RENDERER_WEBGL : gl.RENDERER)), spare = gl.getExtension("WEBGL_lose_context");
    if (spare) spare.loseContext();
    return !IMITATION.test(name);
  }

  // `most`: the dots a frame may hold. `redraw` is called when the browser gives a lost context back
  L.points = (cv, most, redraw) => {
    const gl = window.WebGL2RenderingContext && chip() && cv.getContext("webgl2", { alpha: true, antialias: false });
    if (!gl) return null;
    const place = new Float32Array(most * FLOATS), bytes = new Uint8Array(place.buffer), colour = new Uint32Array(place.buffer);
    const one = new Uint8Array(Uint32Array.BYTES_PER_ELEMENT), packed = new Uint32Array(one.buffer);
    let at = program(gl), n = 0, lost = false;
    cv.addEventListener("webglcontextlost", (e) => { e.preventDefault(); lost = true; }); // phones drop it while the page is away
    cv.addEventListener("webglcontextrestored", () => { lost = false; at = program(gl); redraw(); });
    return {
      begin(w, h, dpr) {
        n = 0;
        if (lost) return;
        gl.viewport(0, 0, cv.width, cv.height); gl.uniform2f(at.screen, w, h); gl.uniform1f(at.dpr, dpr);
      },
      style(rgb, alpha) { one.set(rgb); one[COLOUR_AT] = Math.round(alpha * OPAQUE); },
      dot(x, y, r) { const k = n++ * FLOATS; place[k] = x; place[k + 1] = y; place[k + 2] = r; colour[k + COLOUR_AT] = packed[0]; },
      end() {
        if (lost) return;
        gl.clear(gl.COLOR_BUFFER_BIT);
        gl.bufferData(gl.ARRAY_BUFFER, bytes.subarray(0, n * BYTES), gl.DYNAMIC_DRAW);
        gl.drawArrays(gl.POINTS, 0, n);
      },
    };
  };
})();
