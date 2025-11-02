> **Q2: You need to build a searchable knowledge base chatbot for customer support using an LLM.**
>
> Outline, at a high level, how you would: 
>
> 1. Ingest documents, 
> 2. Store and retrieve them efficiently, 
> 3. Ensure fast and accurate answers to user queries.  

For this question, I will assume the chatbot will leverage Azure AI Foundry and will be hosted on Microsoft Azure as it is the cloud platform I am most familiar with.

# Document Ingestion

## Data collection

First, identify data sources.

Assuming the contents of the knowledge base (eg. helpdesk articles) are in a SharePoint site, a Blob Storage container or a database, build modular data connectors to fetch data from these sources. For example, SharePoint content can be fetched via Microsoft Graph, Blob Storage content can be fetched directly via the Azure SDK and we can use SQLAlchemy to connect to and query from databases. Build additional connectors for external sources, such as a scraping algorithm for webpages. For efficiency, implement SharePoint delta querying using Graph for future ingestion cycles.

## Data processing

As data can come in different formats (eg. PDF, Excel), build modular preprocessors for each format to convert them to structured chunks.

First, extract raw text from each document. For binary or non-plaintext files (eg. PDF), use fast, deterministic parsing tools such as [MarkItDown](https://github.com/microsoft/markitdown) or [PyMuPDF4LLM](https://github.com/pymupdf/pymupdf4llm) to convert their contents to Markdown. To streamline tool usage (and preserve page metadata), convert Word and PowerPoint files to PDF using Microsoft Graph and input them into the same parsing tool. Remove boilerplate from the text (eg. headers, footers, disclaimers) via heuristics.

Also use those parsers to extract images. Extract text from images using OCR libraries or Azure Document Intelligence. For non-textual images, use an Azure OpenAI endpoint for a lightweight LLM to generate image descriptions.

Depending on the use case, for structured data such as Excel files or tabular content, do necessary cleaning using Pandas and either store them in an SQL database, or convert them to natural language statements (eg. "From `file.xlsx`, products of Category A have a warranty period of 5 years.") for vector storage. If the former is preferred, an SQL query generation tool will have to be developed.

Chunk the Markdown text using a strategy depending on user requirements (eg. fixed-size chunking, semantic chunking, overlapping) and enrich them with metadata (including source URL, author, page information, etc.). Generate embeddings for each chunk's Markdown content using an Azure OpenAI embedding model.

## Pipeline orchestration

Orchestrate the workflows for each data source / format into a single main flow. As the connectors and processors are modular, sequential components can be chained / pieced together and independent flows can be run concurrently. I like using the Prefect framework to achieve this.

Deploy the pipeline independently from the chatbot's inference service. For example, it can be deployed as an Azure Function App that triggers at scheduled time intervals.

For each modular operation, implement retry mechanisms and/or fallback options.

# Document storage and retrieval

## Backup storage

Keep a copy of raw or preprocessed Markdown documents in a Blob Storage container. In situations where original data sources are inaccessible, the ingestion pipeline can pull documents from this backup storage.

## Vector storage

Standardise a schema for document chunks and identify fields that should be searchable. At the end of each ingestion cycle, upload the chunks to a vector store index. For easy integration with Azure OpenAI, Azure AI Search is a preferable vector storage.

Create more than one copy of the vector store. Future ingestion cycles should ingest into vector stores not in use to ensure that, in the case of ingestion failure, the chatbot does not retrieve from partially updated data.

## Structured data storage

If there are structured or tabular data whose structure has to be preserved, define the schema of each dataset and write the data to a database (eg. Azure Database for PostgreSQL).

## Retrieval

Use the Azure AI Search SDK to retrieve chunks based on the user query. If using an external vector store, wrap retrieval logic in an API on a separate microservice to keep networking isolated. Feed the top-k chunks to the LLM to generate a response along with citations (eg. document name and page, clickable hyperlink).

If structured data retrieval is involved, an agentic approach might be preferred for the chatbot. Develop an agent to classify the user query's intent (ie. get answers based on information in the vector store or structured data in the database). Route the query to either the vector store retrieval agent or an SQL query generation agent. The latter agent generates and executes the SQL query, and passes the output along with the original prompt to a final agent to generate the response.

# Speed and accuracy

## Speed

Implement timeouts for API endpoints. Set fallbacks to alternative endpoints / models to ensure responses are generated and returned in reasonable time when endpoints are slow or donw.

In production, regularly cache recent common queries (along with well-rated responses based on user feedback) based on semantic similarity as well as retrieved chunks (using Azure Cache for Redis). Implement an initial step to check the query for semantic closeness to the cached queries and return the associated response if close enough, enabling instant answers for frequently asked questions. Check if cached chunks are sufficient to answer the query before performing a search on the remote vector store. 

Implement robust horizontal scaling on the chatbot infrastructure. Scale out application instances when traffic is high and implement laod balancing to distribute incoming requests across instances. Deploy the chatbot using Azure Container Apps for built-in load balancing and autoscaling, or using Azure Kubernetes Service (AKS) for more fine-grained control over infrastructure configurations.

## Accuracy

Refine system prompts with more detailed instructions. Outline clear instructions for each agent. Include definitions / elaboration on acronyms, slang and entities commonly mentioned by target users.  

Rerank retrieved chunks for more accurate results. Either use the built-in Semantic Reranker for Azure AI Search or implement a custom reranker using a lightweight LLM.

For continuous development, monitor user feedback and experiment with improvements at the data (eg. adjusting chunking strategy) and model (eg. adjusting hyperparameters or reasoning steps) levels.

# High-level diagram

Orange box indicates the ingestion service as a Function App and green box indicates the inference service as a Container App.

![Alt text](./q2.png)

