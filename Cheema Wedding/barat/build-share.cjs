const fs = require("node:fs");
const path = require("node:path");

const output = path.join(__dirname, "dist");
fs.cpSync(path.join(__dirname, "public"), output, { recursive: true });
// The address guests are sent (vercel.json: build.env.SITE_HOST); the link preview must point at exactly that address.
const host = process.env.VERCEL_ENV === "production"
  ? process.env.SITE_HOST || process.env.VERCEL_PROJECT_PRODUCTION_URL || process.env.VERCEL_URL
  : process.env.VERCEL_URL;
if (host) {
  const page = path.join(output, "index.html");
  const origin = new URL(`https://${host}`).origin;
  let html = fs.readFileSync(page, "utf8");
  html = html.replace(
    'property="og:image" content="/assets/',
    `property="og:image" content="${origin}/assets/`
  );
  html = html.replace(
    'name="twitter:image" content="/assets/',
    `name="twitter:image" content="${origin}/assets/`
  );
  html = html.replace('property="og:url" content="/"', `property="og:url" content="${origin}/"`);
  fs.writeFileSync(page, html);
}
