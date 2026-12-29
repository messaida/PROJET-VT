import os

# token github optionnel (variable d'environnement)
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")

DOSSIER = os.path.dirname(os.path.abspath(__file__))
SAMPLE_DIR = os.path.join(DOSSIER, "data", "sample")

HEADERS = {"User-Agent": "GraphWatch/1.0 (projet veille USTHB)"}
TIMEOUT = 10

# repos github dont on suit les releases
GITHUB_REPOS = [
    {"repo": "neo4j/neo4j", "techno": "Neo4j"},
    {"repo": "memgraph/memgraph", "techno": "Memgraph"},
    {"repo": "pyg-team/pytorch_geometric", "techno": "PyG"},
    {"repo": "apache/spark", "techno": "GraphX"},
    {"repo": "tigergraph/ecosys", "techno": "TigerGraph"},
    {"repo": "JanusGraph/janusgraph", "techno": "Autre"},
    {"repo": "apache/age", "techno": "Autre"},
    {"repo": "networkx/networkx", "techno": "Autre"},
    {"repo": "dmlc/dgl", "techno": "Autre"},
]
NB_RELEASES = 10

# flux rss : plusieurs urls par blog, on prend la premiere qui marche
RSS_FEEDS = [
    {"nom": "Blog Neo4j", "techno": "Neo4j",
     "urls": ["https://neo4j.com/blog/feed/", "https://medium.com/feed/neo4j"]},
    {"nom": "Blog Memgraph", "techno": "Memgraph",
     "urls": ["https://dev.to/feed/memgraph", "https://medium.com/feed/memgraph"]},
    {"nom": "AWS Database Blog", "techno": None,
     "urls": ["https://aws.amazon.com/blogs/database/feed/"]},
]

# requetes arxiv
ARXIV_URL = "https://export.arxiv.org/api/query"
ARXIV_QUERIES = [
    'all:"graph database"',
    'all:"knowledge graph" AND all:RAG',
    'all:GQL AND all:graph',
    'all:"graph neural network" AND all:scalable',
    'all:"graph analytics" AND all:distributed',
]
ARXIV_MAX = 15

# pages a scraper (pas de flux rss)
WEB_PAGES = [
    {"nom": "GQL Standards", "url": "https://www.gqlstandards.org/", "techno": "GQL"},
    {"nom": "Neo4j release notes", "url": "https://neo4j.com/release-notes/", "techno": "Neo4j"},
    {"nom": "Blog Memgraph (site)", "url": "https://memgraph.com/blog", "techno": "Memgraph"},
    {"nom": "Blog TigerGraph (site)", "url": "https://www.tigergraph.com/blog/", "techno": "TigerGraph"},
    {"nom": "Memgraph release notes", "url": "https://memgraph.com/docs/release-notes",
     "techno": "Memgraph"},
    {"nom": "Neptune engine releases",
     "url": "https://docs.aws.amazon.com/neptune/latest/userguide/engine-releases.html",
     "techno": "Neptune"},
]
MAX_PAR_PAGE = 15

# mots-cles pour detecter la techno (le premier trouve gagne)
MOTS_TECHNO = {
    "Neo4j": ["neo4j"],
    "Memgraph": ["memgraph"],
    "Neptune": ["neptune"],
    "TigerGraph": ["tigergraph"],
    "GraphX": ["graphx"],
    "PyG": ["pytorch geometric", "pyg", "torch_geometric"],
    "GQL": ["gql", "iso/iec 39075", "iso 39075"],
}

# mots-cles par categorie
MOTS_CATEGORIE = {
    "langages_requetes": ["gql", "cypher", "opencypher", "sparql", "gremlin",
                          "query language", "graph query", "pattern matching", "39075"],
    "graph_ai_rag": ["rag", "retrieval-augmented", "retrieval augmented", "graphrag",
                     "knowledge graph", "llm", "embedding", "graph neural", "gnn",
                     "langchain", "llamaindex", "graph ai"],
    "performance_scalabilite": ["benchmark", "scalab", "distributed", "performance",
                                "throughput", "latency", "in-memory", "horizontal",
                                "sharding", "billion", "cluster"],
    "mises_a_jour": ["release", "released", "changelog", "version", "upgrade",
                     "announcing", "new in"],
}

# mots qui comptent pour la pertinence (sans les mots de mise a jour)
MOTS_PERTINENTS = (
    MOTS_CATEGORIE["langages_requetes"]
    + MOTS_CATEGORIE["graph_ai_rag"]
    + MOTS_CATEGORIE["performance_scalabilite"]
    + ["graph database", "graph analytics", "graph", "neo4j", "memgraph",
       "tigergraph", "neptune", "graphx"]
)

SEUIL_SCORE = 3      # en dessous on jette l'item
SEUIL_ML = 0.35      # confiance minimale du classifieur
ALERTE_JOURS = 180   # une alerte doit etre recente
AGE_MAX_JOURS = 365  # on jette ce qui date de plus d'un an
