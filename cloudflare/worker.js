const GITHUB_API = "https://api.github.com";

export default {
  async fetch() {
    return new Response("Zyro tracker dispatcher is running.\\n", {
      headers: { "content-type": "text/plain; charset=utf-8" },
    });
  },

  async scheduled(controller, env) {
    const workflow = env.GITHUB_WORKFLOW || "zyro.yml";
    const ref = env.GITHUB_REF || "main";
    const endpoint =
      `${GITHUB_API}/repos/${env.GITHUB_OWNER}/${env.GITHUB_REPO}/actions/workflows/${workflow}/dispatches`;

    const response = await fetch(endpoint, {
      method: "POST",
      headers: {
        Accept: "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        Authorization: `Bearer ${env.GITHUB_TOKEN}`,
        "Content-Type": "application/json",
        "User-Agent": "zyro-tracker-cloudflare-worker",
      },
      body: JSON.stringify({ ref }),
    });

    if (!response.ok) {
      const details = (await response.text()).slice(0, 500);
      console.error("GitHub workflow dispatch failed", {
        status: response.status,
        details,
      });
      throw new Error(`GitHub dispatch failed with HTTP ${response.status}`);
    }

    console.log("Dispatched Zyro tracker workflow", {
      scheduledTime: new Date(controller.scheduledTime).toISOString(),
      workflow,
      ref,
    });
  },
};
