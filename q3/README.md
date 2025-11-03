> **Q3: You are tasked to build an application that can summarize long documents in both English and Malay.** 
> 
> How would you approach this problem? In your answer, cover: 
>
> 1. Preprocessing steps you’d consider, 
> 2. How you’d handle multilingual support (including possible code-switching), 
> 3. The approach for summarization (extractive vs abstractive, model choice, or LLM usage), 
> 4. How you would evaluate the quality of the summaries.

For this question, I will assume the application will be built with foundation models instead of custom summarisation models with built-from-scratch architectures (justification in LLM Usage).

# High-level diagram

![Alt text](./q3.png)

# Preprocessing

When a document is fed into the application, I would implement the following preprocessing steps:

- Extract raw text from the document to Markdown using parsing tools (eg. MarkItDown for digital PDFs, python-docx for Word files, OCR libraries for images and scanned pages). LLMs are known to perform better on Markdown input.
- Remove boilerplate (eg. headers, footers, disclaimers) via heuristics. These are noisy information.
- Detect and redact personally identifiable information (PII) (eg. using Azure AI Language PII detection), for compliance reasons.
- As we are dealing with long documents, chunk the text based on the model context size. Leave overlaps between chunks to preserve context.
- Identify the language of each chunk using a multilingual language detection model. The [Malaya toolkit](https://malaya.readthedocs.io/en/stable/) contains a transformer-based language detection module for English and Malay.
- Enrich each chunk with language metadata. If one language dominates the chunk (eg. > 90%) based on the detection result, it can be classified as a chunk of that language. Otherwise, tag the chunk as code-switched. Include detection scores in the metadata for explainability.
- For Malay and code-switched chunks, search the text for Arabic characters (based on Unicode properties). Assuming documents are only in English and Malay, these would be Jawi characters; convert them to Rumi script using the Malaya toolkit.
- Chunks are then embedded (see Model Choice below) and uploaded to a vector store.

# Multilingual support

For multilingual support, chunks can be routed to separate models for either English or Malay (see Model Choice below). Output the summary for each chunk in the source language to preserve nuance.

For code-switched chunks, I would route them to either the English or Malay model based on which language shares a larger proportion of the chunk. However, the summary should be generated in the language of adjacent non-code-switched chunks. This should provide better contextual flow between chunks when summaries are concatenated in the hierarchical summarisation strategy (see Summarisation strategy below).

Regardless of model, instructions should be given to preserve Malaysian entities and slang words / phrases in the original language to preserve its meaning.

# Summarisation approach

## Summarisation strategy

I would integrate two summarisation strategies into the application, and a lightweight LLM layer would choose a strategy at the start of the inference pipeline depending on the application's use case or specific instructions given by the user. The logic flow for that strategy is then executed.

The two strategies are:

- **Hierarchical summarisation**
    - Summarise every chunk of the document, then summarise the concatenation of the summarised chunks. Perform this multiple times, recursively, if the concatenated output exceeds the model's context size and still needs to be chunked.
    - Suitable for summarisation tasks where faithfulness to the document and context continuity is important. For example, summarisation of legal documents and medical reports.

- **Retrieval-based summarisation**
    - Based on the user query  (which might include specific instructions like "general summarisation" or "focus on potential risks"), retrieve top-k relevant chunks from the vector store. If all chunks share the same language, they may be concatenated and summarised. If not, summarise each chunk, concatenate their outputs and summarise them. 

As mentioned before, the first summarisation for each chunk should be performed in the source language to preserve nuance. For subsequent summarisations, if concatenated chunks are of different languages, perform the summarisation in the target language intended by the user.

The goal is preserve as much nuance for each language as possible before allowing models to "translate" on their own.

## Extractive vs abstractive

As with summarisation strategies, choosing to summarise either extractively or abstractively depends on the application's use case, type of document, business owner preferences as well as any specific instructions given by the user.

For example, a legal document or medical report summariser has to lean towards extractive summarisation to preserve verbatim information and factual accuracy. An earnings report summariser might lean towards abstractive summarisation to keep insights and findings clear and concise.

I would also extend the strategy selection layer to also choose whether extractive or abstractive summarisation should be performed, depending on document context and user query. The models would be informed of the choice through a system prompt.

## Model choice

Select a global state-of-the-art model (eg. GPT) for English chunks, while Malay chunks can be summarised using ILMU, as it is the best-performing LLM for Malay. This will also make use of each model's relevant embedding model, such as `text-embedding-3-large` for GPT and ILMU's own embedding model.

## LLM usage

As stated in the assumption, I would choose to integrate existing LLMs and foundation models into the application rather than training / building custom models tailored towards Malay and English summarisation. While the latter approach can be more lightweight, cost-efficient and easier to enforce summarisation strategies (including extractive vs abstractive), I believe that the reliability and smaller R&D effort required of foundation models is a fair trade-off to build a robust summarisation application.

# Quality evaluation

Quality of the summaries would be evaluated offline using model and human-based evaluators, as well as online via user feedback.

For offline evaluation, reference summaries should be created by humans with subject matter expertise in the domain of each document. For extractive summarisation, the generated summary can be evaluated using ROUGE (measures overlap of words between generated and reference summaries). For abstractive summarisation, a semantic similarity scorer such as [BERTScore](https://medium.com/@abonia/bertscore-explained-in-5-minutes-0b98553bfb71) (for English) and the Malaya toolkit's semantic similarity module (for Malay) is preferred. For the retrieval-based summarisation strategy, the retrieval logic can also be evaluated using precision@k and recall@k metrics.

Online evaluation can be done by allowing users to rate generated summaries and correct them in the application frontend. Data collected from this evaluation can be used to identify specific areas where the application performs poorly, such as a particular language or specific document topics/domains.
