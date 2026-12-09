/** @type {import('next').NextConfig} */
const nextConfig = {
  // Čisto statická stránka: žiadny server, všetok obsah je v kóde.
  output: "export",
  images: { unoptimized: true },
};

export default nextConfig;
