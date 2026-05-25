package minimax

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"net/http"
	"regexp"
	"strings"
	"time"
)

type Client struct {
	apiKey    string
	baseURL   string
	modelName string
	client    *http.Client
}

func NewClient(apiKey string) *Client {
	return &Client{
		apiKey:    apiKey,
		baseURL:   "https://api.minimax.io/v1",
		modelName: "MiniMax-M2.5",
		client: &http.Client{
			Timeout: 60 * time.Second,
		},
	}
}

type EmbeddingRequest struct {
	Model string   `json:"model"`
	Type  string   `json:"type"`
	Texts []string `json:"texts"`
}

type BaseResp struct {
	StatusCode int    `json:"status_code"`
	StatusMsg  string `json:"status_msg"`
}

type EmbeddingResponse struct {
	Vectors  [][]float32 `json:"vectors"`
	BaseResp BaseResp    `json:"base_resp"`
}

func (c *Client) EmbedQuery(ctx context.Context, query string) ([]float32, error) {
	resp, err := c.EmbedBatch(ctx, []string{query}, "query")
	if err != nil {
		return nil, err
	}
	if len(resp) == 0 {
		return nil, fmt.Errorf("no embedding returned")
	}
	return resp[0], nil
}

func (c *Client) EmbedBatch(ctx context.Context, texts []string, embedType string) ([][]float32, error) {
	if embedType == "" {
		embedType = "db"
	}
	reqBody := EmbeddingRequest{
		Model: "embo-01",
		Type:  embedType,
		Texts: texts,
	}
	reqJSON, err := json.Marshal(reqBody)
	if err != nil {
		return nil, err
	}

	req, err := http.NewRequestWithContext(ctx, "POST", c.baseURL+"/embeddings", bytes.NewBuffer(reqJSON))
	if err != nil {
		return nil, err
	}
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("Authorization", "Bearer "+c.apiKey)

	resp, err := c.client.Do(req)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusOK {
		return nil, fmt.Errorf("minimax api returned status: %d", resp.StatusCode)
	}

	var embedResp EmbeddingResponse
	if err := json.NewDecoder(resp.Body).Decode(&embedResp); err != nil {
		return nil, err
	}

	if embedResp.BaseResp.StatusCode != 0 {
		return nil, fmt.Errorf("minimax api error: %s (code %d)", embedResp.BaseResp.StatusMsg, embedResp.BaseResp.StatusCode)
	}

	return embedResp.Vectors, nil
}

type ChatMessage struct {
	Role    string `json:"role"`
	Content string `json:"content"`
}

type ChatRequest struct {
	Model    string        `json:"model"`
	Messages []ChatMessage `json:"messages"`
}

type ChatChoice struct {
	Index        int         `json:"index"`
	Message      ChatMessage `json:"message"`
	FinishReason string      `json:"finish_reason"`
}

type Usage struct {
	PromptTokens     int `json:"prompt_tokens"`
	CompletionTokens int `json:"completion_tokens"`
	TotalTokens      int `json:"total_tokens"`
}

type ChatResponse struct {
	Choices  []ChatChoice `json:"choices"`
	BaseResp BaseResp     `json:"base_resp"`
	Usage    Usage        `json:"usage"`
}

func (c *Client) GenerateContent(ctx context.Context, systemInstruction string, messages []ChatMessage) (string, Usage, error) {
	var reqMessages []ChatMessage
	if systemInstruction != "" {
		reqMessages = append(reqMessages, ChatMessage{
			Role:    "system",
			Content: systemInstruction,
		})
	}
	reqMessages = append(reqMessages, messages...)

	reqBody := ChatRequest{
		Model:    c.modelName,
		Messages: reqMessages,
	}
	reqJSON, err := json.Marshal(reqBody)
	if err != nil {
		return "", Usage{}, err
	}

	req, err := http.NewRequestWithContext(ctx, "POST", c.baseURL+"/chat/completions", bytes.NewBuffer(reqJSON))
	if err != nil {
		return "", Usage{}, err
	}
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("Authorization", "Bearer "+c.apiKey)

	resp, err := c.client.Do(req)
	if err != nil {
		return "", Usage{}, err
	}
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusOK {
		return "", Usage{}, fmt.Errorf("minimax api returned status: %d", resp.StatusCode)
	}

	var chatResp ChatResponse
	if err := json.NewDecoder(resp.Body).Decode(&chatResp); err != nil {
		return "", Usage{}, err
	}

	if chatResp.BaseResp.StatusCode != 0 {
		return "", Usage{}, fmt.Errorf("minimax api error: %s (code %d)", chatResp.BaseResp.StatusMsg, chatResp.BaseResp.StatusCode)
	}

	if len(chatResp.Choices) == 0 {
		return "", Usage{}, fmt.Errorf("no response text returned from minimax")
	}

	content := chatResp.Choices[0].Message.Content
	re := regexp.MustCompile(`(?s)<think>.*?</think>`)
	content = re.ReplaceAllString(content, "")
	return strings.TrimSpace(content), chatResp.Usage, nil
}
