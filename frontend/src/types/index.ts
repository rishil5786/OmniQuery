export interface IngestedPage {
  url: string;
  title: string;
  chunksAdded: number;
}

export interface SourceSnippet {
  title: string;
  url: string;
  snippet: string;
  score: number;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  sources?: SourceSnippet[];
}
