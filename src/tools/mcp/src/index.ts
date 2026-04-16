import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from "@modelcontextprotocol/sdk/types.js";

const server = new Server(
  {
    name: "nexus-auditor-mcp",
    version: "1.0.0",
  },
  {
    capabilities: {
      tools: {},
    },
  }
);

/**
 * Simulated legacy database for sales records
 */
const SIMULATED_SALES_DB: Record<string, { volume: number; transaction_count: number }> = {
    "90210": { volume: 500000, transaction_count: 250 },
    "10001": { volume: 150000, transaction_count: 120 },
    "60601": { volume: 75000, transaction_count: 45 },
    "77001": { volume: 300000, transaction_count: 180 },
    "30301": { volume: 20000, transaction_count: 10 },
};

server.setRequestHandler(ListToolsRequestSchema, async () => {
  return {
    tools: [
      {
        name: "query_sales_records",
        description: "Queries simulated legacy ERP sales volume and transaction count for a specific zip code.",
        inputSchema: {
          type: "object",
          properties: {
            zip_code: {
              type: "string",
              description: "The 5-digit zip code to query sales records for.",
            },
          },
          required: ["zip_code"],
        },
      },
    ],
  };
});

server.setRequestHandler(CallToolRequestSchema, async (request) => {
  if (request.params.name === "query_sales_records") {
    const zipCode = (request.params.arguments as any).zip_code;
    const record = SIMULATED_SALES_DB[zipCode] || { volume: 0, transaction_count: 0 };

    return {
      content: [
        {
          type: "text",
          text: JSON.stringify({
            zip_code: zipCode,
            sales_volume: record.volume,
            transaction_count: record.transaction_count,
            status: record.volume > 0 ? "Records found" : "No records found for this zip code",
            timestamp: new Date().toISOString(),
          }, null, 2),
        },
      ],
    };
  }

  throw new Error("Tool not found");
});

async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
}

main().catch((error) => {
  console.error("Server error:", error);
  process.exit(1);
});
