from processing import filter as f


def it(title, content="", type="article", techno="Autre", url=None):
    return {"title": title, "content": content, "type": type, "techno": techno,
            "url": url or "https://x.test/" + title}


def test_detecter_techno():
    assert f.detecter_techno(it("Neo4j 5 est sorti")) == "Neo4j"
    assert f.detecter_techno(it("Le standard GQL arrive")) == "GQL"
    assert f.detecter_techno(it("Faire des gateaux")) == "Autre"


def test_graphql_nest_pas_gql():
    assert f.detecter_techno(it("Introduction to GraphQL APIs")) == "Autre"


def test_techno_de_la_source_conservee():
    assert f.detecter_techno(it("blabla", techno="Memgraph")) == "Memgraph"


def test_categorie_mots_cles():
    assert f.categorie_mots_cles(it("Cypher et GQL query language")) == "langages_requetes"
    assert f.categorie_mots_cles(it("Benchmark de scalabilite distribuee")) == "performance_scalabilite"


def test_classifieur():
    cat = f.categorie_ml(it("Knowledge graph and RAG to improve LLM answers"))
    assert cat == "graph_ai_rag"


def test_release_toujours_mises_a_jour():
    assert f.choisir_categorie(it("neo4j/neo4j 5.0", type="release")) == "mises_a_jour"


def test_filtrer_jette_hors_sujet_et_doublons():
    items = [
        it("Neo4j et knowledge graph pour RAG", url="u1"),
        it("Neo4j et knowledge graph pour RAG", url="u2"),   # meme titre
        it("Recette de cuisine", "des gateaux", url="u3"),
        it("Autre article Memgraph benchmark", url="u1"),    # meme url
    ]
    res = f.filtrer(items)
    assert len(res) == 1
    assert res[0]["techno"] == "Neo4j"
    assert res[0]["score"] >= 3


def test_modele_absent_repli(monkeypatch):
    monkeypatch.setattr(f, "_modele", False)
    assert f.categorie_ml(it("truc")) is None
    assert f.choisir_categorie(it("Cypher query language")) == "langages_requetes"


def test_techno_de_la_source_ne_suffit_pas():
    # un lien de menu d'un site Memgraph ne doit pas passer juste parce que le site parle de Memgraph
    items = [it("Read our privacy policy and terms of service here", techno="Memgraph", url="m1")]
    assert f.filtrer(items) == []


def test_trop_ancien_jete():
    vieux = it("Neo4j knowledge graph RAG", url="v1")
    vieux["published_at"] = "2015-01-01T00:00:00"
    recent = it("Neo4j knowledge graph RAG recent", url="v2")
    recent["published_at"] = "2099-01-01T00:00:00"
    assert [x["url"] for x in f.filtrer([vieux, recent])] == ["v2"]


def test_sans_date_pas_jete():
    x = it("Neo4j knowledge graph RAG", url="v3")
    x["published_at"] = "2015-01-01T00:00:00"
    x["date_inconnue"] = True
    assert len(f.filtrer([x])) == 1


def test_hors_sujet_sans_graphe_jete():
    x = it("Amazon ElastiCache launches", "Valkey Search cluster performance benchmark throughput latency", url="e1")
    assert f.filtrer([x]) == []


def test_sujet_graphe_sans_techno_garde():
    x = it("Benchmark of a distributed graph engine", "throughput and latency on large graphs", url="e2")
    assert len(f.filtrer([x])) == 1
