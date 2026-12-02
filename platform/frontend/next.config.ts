import type { NextConfig } from "next";
const config:NextConfig={async rewrites(){return [{source:"/api/:path*",destination:(process.env.API_ORIGIN||"http://localhost:8000")+"/api/:path*"}]}};
export default config;

