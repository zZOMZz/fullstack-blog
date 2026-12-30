/** 容器健康检查用：只说明 Next.js 能响应，不请求 FastAPI，避免后端故障时前端也被判定为不健康。 */
export function GET() {
  return Response.json({ status: "ok" });
}
