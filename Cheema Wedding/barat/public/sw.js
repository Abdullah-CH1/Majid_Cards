// Keep invitation updates, animation frames and streaming audio on the normal
// network path. Only an offline app launch needs a substitute response.
self.addEventListener("fetch", event => {
  const request = event.request;
  if (request.mode !== "navigate" || request.method !== "GET" ||
      new URL(request.url).origin !== self.location.origin) return;
  event.respondWith(fetch(request).catch(() => new Response(`<!doctype html>
    <html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
    <meta name="theme-color" content="#f7f0e3"><title>Invitation offline</title>
    <style>body{margin:0;min-height:100vh;min-height:100dvh;display:grid;place-items:center;background:#f7f0e3;color:#513c27;font:1rem/1.5 Georgia,serif;text-align:center}main{max-width:28em;padding:2em}a{color:inherit}</style>
    <main><h1>Your invitation</h1><p>Please reconnect to open the envelope.</p>
    <a href="/">Try again</a></main></html>`,
    { status: 503, headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store" } }
  )));
});
