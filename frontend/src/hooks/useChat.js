import { useState, useCallback } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { sendChatMessage, getChatHistory } from '../utils/api';

export function useChat(analysisId) {
  const queryClient = useQueryClient();
  const [isSending, setIsSending] = useState(false);
  const [localMessages, setLocalMessages] = useState([]);

  const { data: history, isLoading, error } = useQuery({
    queryKey: ['chat', analysisId],
    queryFn: () => getChatHistory(analysisId),
    enabled: !!analysisId,
    staleTime: 1000 * 60 * 5,
    refetchOnWindowFocus: false,
  });

  const messages = localMessages.length > 0
    ? localMessages
    : history?.messages || history || [];

  const sendMessage = useCallback(
    async (question) => {
      if (!question.trim() || !analysisId) return;

      const userMessage = {
        id: `user-${Date.now()}`,
        role: 'user',
        content: question,
      };

      setLocalMessages((prev) => [...prev, userMessage]);
      setIsSending(true);

      try {
        const response = await sendChatMessage(analysisId, question);

        const assistantMessage = {
          id: `assistant-${Date.now()}`,
          role: 'assistant',
          content: response.answer || response.content || response.message || 'I could not generate an answer for this question.',
          sources: response.sources || response.citations || [],
        };

        setLocalMessages((prev) => [...prev, assistantMessage]);
      } catch (err) {
        const errorMessage = {
          id: `error-${Date.now()}`,
          role: 'assistant',
          content:
            'Sorry, I could not process your question. Please check your connection and try again.',
          isError: true,
        };
        setLocalMessages((prev) => [...prev, errorMessage]);
      } finally {
        setIsSending(false);
      }
    },
    [analysisId]
  );

  return {
    messages,
    isLoading,
    isSending,
    sendMessage,
    error,
  };
}

export default useChat;
