// 保证这个文件只在服务端使用，被浏览器端组件误引入时构建会直接报错
import "server-only";

type Readiness = {
  status: "ok" | "unavailable";
  database: "ok" | "unavailable";
};

/** 由 Next.js 服务端请求 FastAPI 的就绪检查。连不上时返回 null。 */
export async function getReadiness(): Promise<Readiness | null> {
  const baseUrl = process.env.API_INTERNAL_URL ?? "http://localhost:8000";
  try {
    const response = await fetch(`${baseUrl}/api/ready`, {
      cache: "no-store", // 状态要实时，不使用缓存
      signal: AbortSignal.timeout(5000), // 最多等 5 秒，避免页面一直卡住
    });
    // 503 也带有正常的响应体，说明 FastAPI 活着，只是数据库不可用
    if (!response.ok && response.status !== 503) return null;
    return (await response.json()) as Readiness;
  } catch (error) {
    console.error("请求 API 失败:", error);
    return null;
  }
}
