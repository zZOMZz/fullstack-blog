import { connection } from "next/server";
import { Suspense } from "react";

import { getReadiness } from "@/lib/api";

function StatusRow({ name, ok }: { name: string; ok: boolean }) {
  return (
    <li className="flex items-center justify-between py-3">
      <span>{name}</span>
      <span
        className={
          ok
            ? "text-green-700 dark:text-green-400"
            : "text-red-700 dark:text-red-400"
        }
      >
        {ok ? "正常" : "不可用"}
      </span>
    </li>
  );
}

async function ServiceStatus() {
  // 等到有人访问时才查询，否则执行 next build 时就会去请求 API
  await connection();
  const readiness = await getReadiness();
  return (
    <ul className="divide-y divide-foreground/10">
      <StatusRow name="Next.js" ok />
      <StatusRow name="FastAPI" ok={readiness !== null} />
      <StatusRow name="PostgreSQL" ok={readiness?.database === "ok"} />
    </ul>
  );
}

export default function Home() {
  return (
    <main className="mx-auto max-w-xl px-6 py-24">
      <h1 className="text-3xl font-bold">Hello World</h1>
      <p className="mt-3 mb-8 text-foreground/70">
        博客正在搭建中，各服务状态：
      </p>
      {/* 标题先显示，状态查到后再补上；等待期间显示 fallback */}
      <Suspense fallback={<p>检查中…</p>}>
        <ServiceStatus />
      </Suspense>
    </main>
  );
}
