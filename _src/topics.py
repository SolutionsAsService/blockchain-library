"""Topic taxonomy and the hand-kept corrections to the keyword classifier.

A paper's folder is its primary topic. `auto_topics` scores every paper against keyword lists, then OVERRIDE (file name ->
topic) fixes the ones a person looked at and disagreed with. Titles come from the PDF's own metadata when it is a real
title, else from the first page (TITLES) or the file name."""
import re

TOPICS = [
    ("bitcoin", "Bitcoin", "Protocol, network, mining and the economy of the first blockchain."),
    ("ethereum", "Ethereum & smart contracts", "The EVM, Solidity, contract verification, tokens and ICOs."),
    ("consensus", "Consensus & fault tolerance", "Byzantine agreement, Paxos, PBFT, proof of work, stake and their cousins."),
    ("scaling", "Scaling & interoperability", "Sharding, sidechains, payment and state channels, block size."),
    ("privacy", "Privacy & cryptography", "Zero-knowledge, ring signatures, mixing, secret sharing, ECDSA."),
    ("security", "Attacks & security", "Selfish mining, eclipse and double-spend attacks, contract bugs, Ponzi schemes."),
    ("platforms", "Platforms & whitepapers", "Hyperledger, Corda, IOTA, Polkadot and other systems, in their own words."),
    ("industry", "Finance, industry & policy", "Bank and consultancy reports, regulation, use cases, central-bank studies."),
    ("foundations", "Foundations & guides", "Surveys, books, lectures, distributed-systems background and developer guides."),
]
SLUGS = [t[0] for t in TOPICS]

KEYWORDS = {
 "bitcoin": r"bitcoin|\bbtc\b|utxo|satoshi|nakamoto|asicboost|mining|mempool|double.?spend|bitfury|counterparty|data insertion",
 "ethereum": r"ethereum|solidity|\bevm\b|smart.?contract|serpent|\bdapp|\bether\b|kevm|\bico\b|token|vitalik|beigepaper",
 "consensus": r"consensus|byzantine|\bbft\b|pbft|paxos|\braft|proof.of.(stake|work|activity|idle|luck|authority)|\bpos\b|\bpow\b|casper|avalanche|snowflake|hashgraph|honey badger|fault.toler|\bpoa\b|aura|longest chain|replication",
 "scaling": r"sharding|shard|sidechain|drivechain|lightning|payment channel|state channel|plasma|scalab|scaling|throughput|block size|capacity|bitcoin-ng|ghost|mini-blockchain|polkadot|interoperab",
 "privacy": r"privacy|anonym|zero.knowledge|snark|ring signature|confidential|mixing|coinshuffle|homomorphic|secret sharing|multiparty|multi-party|blind sig|bulletproof|encrypt|cryptograph|elliptic|ecdsa|signature|key recovery|cipher|attribute-based|hash",
 "security": r"attack|vulnerab|eclipse|selfish|dos_|\bdos\b|malleab|exploit|breaking|suicidal|weak curves|backdoor|danger|risk|ponzi|laundering|deanonym|manipulat|security|adversar|safe smart",
 "platforms": r"whitepaper|white paper|white-paper|hyperledger|corda|quorum|iota|tangle|dagcoin|byteball|nxt|polkadot|\beos|factom|multichain|bigchaindb|chainlink|golem|sonm|stellar|syscoin|equibit|enigma|blockstack|ipfs|kadena|chronobank|laborx|aeternity|æternity|infinity|ubiq|hawk|coco|open-transactions|blockfreight|simplicity",
 "industry": r"bank|finra|goldman|credit.suisse|fintech|financial|finance|regulat|legal|\blaw\b|directive|securities|government|parliament|legislation|capital market|post.trad|settlement|energy|pwc|bain|federal reserve|fedcoin|project ubin|project-hamilton|central bank|economy|economic|oportunit|opportunit|disrupt|barclays|use cases|\br3\b|standards|future of finance|futur of finance|insurance|healthcare|automotive",
 "foundations": r"survey|overview|introduction|intro_|intro to|primer|guide|\bbook\b|mastering|princeton|distributed system|thesis|presentation|training|landscape|ontology|core concepts|cryptoeconomics|dissection|history|technical background|docs|documentation|kotlin|ruby|\blab\d",
}
PRIORITY = ["platforms", "industry", "scaling", "consensus", "privacy", "security", "ethereum", "bitcoin", "foundations"]

OVERRIDE = {
 # platforms list mixed in papers the keyword "whitepaper"/names pulled in
 "Blockchain Consensus Protocols in the Wild": "consensus", "Avalanche vs The new IOTA": "consensus",
 "AsicBoostWhitepaperrev5": "bitcoin", "Is Stellar As Secure": "security", "stellar-consensus-protocol": "consensus",
 "Hawk": "privacy", "Equilibria in the Tangle": "consensus", "Cryptography and Protocols in hyperledger": "privacy",
 "Hyperledger scalability": "scaling", "bitcoin white paper": "bitcoin", "bitfury_whitepaper_shared_send": "privacy",
 "Kadena-Confidentiality": "privacy", "bank-2020": "industry", "Ethereum_white_paper": "ethereum", "0x_white_paper": "ethereum",
 "simplicity": "ethereum", "ubiq-report": "scaling", "Introduction to Hyper-ledger Fabric": "platforms",
 # industry
 "Beyond economics of proof of work": "consensus", "Bitcoin_Technical_Background": "bitcoin", "Performance and Scalability of Blockchain": "scaling",
 "Do you need a Blockchain": "foundations", "Overview of Blockchain and big data": "foundations", "The Evolution of the Bitcoin Economy": "bitcoin",
 "intro_cryptoeconomics": "foundations", "lamport-paxos": "consensus", "universal-payment-channels": "scaling", "bitcoin economic study": "bitcoin",
 "Certified Management of Financial Contracts": "ethereum", "Composing financial contracts": "ethereum", "public-vs-private": "foundations",
 "Integrity-Forum": "foundations", "AutonomousNEXT_TokenMania": "industry", "Initial Coin Offerings": "industry",
 # consensus
 "Blockchain Anomaly": "security", "Consensus does not Make Bitcoin Safer": "security", "Danger of Private Blockchain": "security",
 "On the Danger of Private Blockchains": "security", "Distributed Systems and consensus": "foundations", "Thesis_Defense": "consensus",
 # privacy
 "A Survey on Security and Privacy Issues of Bitcoin": "security", "Analysis of hashrate-based double-spending": "security",
 "Blockchain-Free Cryptocurrencies": "consensus", "free blockchain": "consensus", "Private Key Recovery Combination Attacks": "security",
 "preneel_blockchain": "foundations", "A_Distributed_Public_Key_Infrastructure": "privacy",
 "A Novel Method for Decentralised Peer-to-Peer Software License": "ethereum",
 # security
 "Analysis of the Blockchain Protocol in Asynchronous Networks": "consensus", "Secure High-Rate Transaction Processing": "scaling",
 "Ghost protocol": "scaling", "us-fsi-blockchain-risk-management": "industry", "BlockchainPKI": "privacy", "Turning a PKI Around": "privacy",
 # ethereum
 "training_plan": "foundations", "Toward a 12-second Block Time": "scaling",
 # bitcoin
 "SpaceMint": "consensus", "public-vs-private-pt2": "foundations", "atomically-trading-roger": "scaling",
}

TITLES = {
 "3Party-OW-iftach": "An (Almost) Optimally Fair 3-Party Coin-Flipping", "3dsecure": "Verified by Visa and MasterCard SecureCode (3-D Secure)",
 "Andrew_Keys": "Intro to the Blockchain (ConsenSys)", "bc as conector": "The Blockchain as a Software Connector",
 "BTRUST": "BTrust: a Blockchain-based Trust Management Protocol for Resource Sharing", "Thesis_Defense": "Tendermint: Byzantine Fault Tolerance in the Age of Blockchains (defense slides)",
 "Buchman_Ethan_201606_MAsc": "Tendermint: Byzantine Fault Tolerance in the Age of Blockchains (thesis)", "NaPo_Blockchain_webb": "Blockkedjan (Näringspolitiskt forum rapport #15, Swedish)",
 "ubiq-report": "Block Gas Limits vs. Transactional Throughput: the Ubiq Platform", "mbc13-moeser-paper": "Money Laundering Tools in the Bitcoin Ecosystem (early version)",
 "IBM_lab2": "Lab: Explore the IBM Blockchain service on Bluemix", "IBM_lab3": "Lab: Create and deploy chaincode on the IBM Blockchain service",
 "Blockchain-Technology-report": "Blockchain technology: is it building a brighter future? (IBA)", "Core Concepts, Challenges, and Future Directions": "Blockchain: Core Concepts, Challenges, and Future Directions",
 "file.2016_rubykaigi": "A proposal of a new concurrency model for Ruby 3 (RubyKaigi 2016)", "power-fault-tolerance": "Power Fault Tolerance (technical report)",
 "pow_and_pos": "Decred: Proof of Work and Proof of Stake (DTB001)", "enigma_full": "Enigma: Decentralized Computation Platform with Guaranteed Privacy",
 "adversary in blockchain": "Blockchain Protocols: The Adversary is in the Details", "bitsniffer": "BitSniffer: a tool for linkability analysis",
 "Blockchain Consensus.pdf": "Blockchain Consensus (Crain, Gramoli, Larrea, Raynal)", "Block Size Increase": "Block Size Increase (BitFury)",
 "Ghost protocol": "Secure High-Rate Transaction Processing in Bitcoin (GHOST)", "Secure High-Rate Transaction Processing": "Secure High-Rate Transaction Processing in Bitcoin",
 "Overview of Blockchain and big data": "Operational Overview of Blockchain Platforms and Big Data", "zero proof of K": "A Survey of Zero-Knowledge Proofs with Applications to Cryptography",
 "secret sharing": "Secret Sharing (lecture notes)", "whitepaper crypto note": "CryptoNote v2.0", "Swap A Peer": "Swap: a Peer-to-Peer Protocol for Trading Ethereum Tokens",
 "FSDC Paper_FinTech_E": "The Future of FinTech in Hong Kong (FSDC Paper 29)", "futur of finance": "The Future of Finance (equity research, March 2015)",
 "png-t08": "Are We Really Ready for Blockchain?", "preneel_blockchain": "Blockchain: Distributed Trust (Preneel)", "presentation_Bitcoin": "The Bitcoin protocol (talk, Leganés 2014)",
 "bitcoin-protocol": "The Bitcoin Protocol (van Rooyen, 2014)", "bitcoin economic study": "Bitcoin: Ringing the Bell for a New Asset Class (research report)",
 "utxo analysis": "Analysis of the Bitcoin UTXO Set", "Integrity-Forum": "Does Technology Against Corruption Always Lead to Benefit? Risks of the Blockchain",
 "Digital_Economy_Outlook": "Digital Economy Outlook: smart contracts", "Confidentiality+and+Privacy+Summary": "Summary of the R3 Confidentiality and Privacy Report",
 "Blockchains and Smart Contracts for": "Blockchains and Smart Contracts for the Internet of Things", "qrp-secure": "QRP: a secure authentication method using QR codes",
 "Untangling Blockchain": "Untangling Blockchain: a Data Processing View of Blockchain Systems", "Permissioned-distributed-ledgers": "Consensus-as-a-service: the emergence of permissioned, distributed ledger systems",
 "JohnDavies": "Blockchain: disruptive service or just another buzzword?", "decentralizedapplicationswithethereum-sample": "Building Decentralized Applications with Ethereum (sample)",
 "sidechains": "Enabling Blockchain Innovations with Pegged Sidechains", "Keyless Signatures": "Keyless Signatures' Infrastructure: Global Distributed Hash-Trees",
 "legislation_francaise": "Journal officiel de la République française, 23 May 2017 (blockchain text)", "european parliment": "How blockchain technology could change our lives (European Parliament)",
 "plasma": "Plasma: Scalable Autonomous Smart Contracts", "Paxos Systems": "Consensus in the Cloud: Paxos Systems Demystified", "Byzantine Agreement": "Byzantine Agreement (distributed-computing lecture chapter)",
 "The-Blockchain-Landscape": "The Blockchain Landscape", "Blockchain-Risks-and-Opps": "Risks and Opportunities for Systems Using Blockchain and Smart Contracts",
 "blockchain oportunities and risk": "Opportunities and Risks of Blockchain Technologies (Dagstuhl seminar 17132)", "Do you need a Blockchain": "Do You Need a Blockchain?",
 "public-vs-private-pt1": "Public versus Private Blockchains, Part 1: Permissioned", "public-vs-private-pt2": "Public versus Private Blockchains, Part 2: Permissionless",
 "State Channels - an explanation": "State Channels: an explanation (Jeff Coleman)", "Proof of Idle": "Proof of Idle (abhi shelat)", "Experiences with Scaling": "Experiences with Scaling Blockchains",
 "Blockchain Anomaly": "The Blockchain Anomaly", "free blockchain": "Blockchain-Free Cryptocurrencies: a Rational Framework for Truly Decentralised Fast Transactions",
 "Performance and Scalability of Blockchain": "Performance and Scalability of Blockchain Networks and Smart Contracts (thesis)",
 "Nodes in the Bitcoin Network": "Nodes in the Bitcoin Network: Comparative Study and Survey", "princeton_bitcoin_book": "Bitcoin and Cryptocurrency Technologies (Princeton draft)",
 "Mastering_Bitcoin": "Mastering Bitcoin (Antonopoulos)", "kotlin-docs": "Kotlin documentation", "solidity documentation": "Solidity documentation", "solidity.pdf": "Solidity documentation (second copy)",
 "Hyperledger scalability": "Hyperledger Fabric: scalability", "Architecture of the Hyperledger": "Architecture of the Hyperledger Blockchain Fabric", "ArchitectureoftheHyperledge": "Architecture of the Hyperledger Blockchain Fabric (second copy)",
}

TITLES.update({
 "a Blockchain Protocol Based on Synchronous": "CP-consensus: a Blockchain Protocol Based on Synchronous Timestamps of Compass Satellite",
 "a memory bound graph-theoretic": "Cuckoo Cycle: a memory-bound graph-theoretic proof-of-work", "atomically-trading-roger": "Atomically Trading with Roger: Gambling on the success of a hardfork",
 "bank-2020": "Blockchain: Powering the Internet of Value", "beigepaper": "Beigepaper: An Ethereum Technical Specification", "bigchaindb-whitepaper": "BigchainDB: A Scalable Blockchain Database",
 "bitcoin_manipulation_market": "Price Manipulation in the Bitcoin Ecosystem", "bitcoin white paper": "Bitcoin: A Peer-to-Peer Electronic Cash System", "bitcoin-p2p-fanti": "Anonymity in the Bitcoin Peer-to-Peer Network",
 "blurred-lines": "Blurred lines: How FinTech is shaping Financial Services (Global FinTech Report, March 2016)", "corda-introductory": "Corda: An Introduction", "corda-technical": "Corda: A distributed ledger",
 "dagcoin-v41": "DagCoin (draft, September 2015)", "digital_assets_on_public_blockchains-1": "Digital Assets on Public Blockchains (BitFury white paper, second copy)", "digital assets on public": "Digital Assets on Public Blockchains (BitFury white paper)",
 "Digital Assets on Public Blockchains": "Digital Assets on Public Blockchains (BitFury white paper)", "ecdsa_bitcoin": "An Introduction to Bitcoin, Elliptic Curves and the Mathematics of ECDSA", "eclipse attack BTC": "Eclipse Attacks on Bitcoin's Peer-to-Peer Network",
 "embracing-innovation": "Embracing Innovation in Government: Global Trends 2017", "equibit": "Equibit: A Peer-to-Peer Electronic Equity System", "ethereum-homestead": "Ethereum Homestead Documentation (release 0.1)",
 "facebookiq": "Millennials + money: the unfiltered journey (Facebook IQ, January 2016)", "Hawk.pdf": "Hawk: The Blockchain Model of Cryptography and Privacy-Preserving Smart Contracts", "intro_cryptoeconomics": "Introduction to Cryptoeconomics",
 "ipfs-p2p": "IPFS: Content Addressed, Versioned, P2P File System (draft 3)", "laborx-whitepaper": "Chronobank phase 2: LaborX decentralised marketplace", "lamport-paxos": "The Part-Time Parliament (Paxos)",
 "lightning-network-paper": "The Bitcoin Lightning Network: Scalable Off-Chain Instant Payments", "open-transactions": "Open-Transactions: Secure Contracts between Untrusted Parties", "pos-vs-pow": "Proof of Stake versus Proof of Work (BitFury white paper)",
 "privacy in bitcoin": "Evaluating User Privacy in Bitcoin", "pwc_blockchain": "Blockchain: an opportunity for energy producers and consumers? (PwC)", "securities-law-framework": "A Securities Law Framework for Blockchain Tokens",
 "simplicity": "Simplicity: A New Language for Blockchains", "stellar-consensus-protocol": "The Stellar Consensus Protocol: A Federated Model for Internet-level Consensus", "syscoin": "Syscoin: A Peer-to-Peer Electronic Cash System with Blockchain-Based Services",
 "tangle.pdf": "The Tangle (IOTA, version 0.5)", "training_plan": "Ethereum training course (plan)", "universal-payment-channels": "Universal Payment Channels", "us-fsi-blockchain-risk-management": "Blockchain risk management (US financial services)",
 "useful proof of work": "Proofs of Useful Work", "vitalik.ca_files_mauve_paper": "Ethereum 2.0 Mauve Paper", "whitepaper_chronobank": "Chronobank phase 1: a non-volatile digital token backed by labour-hours",
 "æternity": "Æternity blockchain: the trustless, decentralized and purely functional oracle machine",
})

def clean_name(f):
    s = re.sub(r"\.(pdf|PDF)$", "", f).replace("_", " ").replace("+", " ")
    return re.sub(r"\s+", " ", s).strip(" .-")

def match(table, f):
    for k, v in table.items():
        if f.startswith(k) or k in f:
            return v
    return None

def tidy_title(t):
    t = re.sub(r"^[\W\d]*mm(?=[A-Z])", "", t.strip())          # a stray "-10mm" prefix some PDFs carry
    t = re.sub(r"\s+", " ", t.lstrip("-–—:. "))
    return t[:1].upper() + t[1:]

def title_of(f, meta_title=""):
    t = match(TITLES, f)
    if t:
        return t
    bad = re.search(r"microsoft|\.pdf|\.doc|untitled|powerpoint|^slide|^creator|^subject|^\d+$|^\s*$", meta_title or "", re.I)
    if meta_title and 12 < len(meta_title) < 150 and not bad:
        return tidy_title(meta_title)
    return clean_name(f)

def auto_topics(f, title, text):
    name = (f + " " + title).lower()
    head = re.sub(r"\s+", " ", (text or "")[:2500]).lower()
    sc = {k: 3 * len(re.findall(p, name)) + min(6, len(re.findall(p, head))) * 0.5 for k, p in KEYWORDS.items()}
    tags = [k for k in PRIORITY if sc[k] >= 1.5]
    strong = [k for k in PRIORITY if sc[k] >= 3]
    primary = (strong or tags or ["foundations"])[0]
    forced = match(OVERRIDE, f)
    if forced:
        primary = forced
    others = [t for t in tags if t != primary][:3]
    return primary, others


# Year corrections for papers whose first pages cite an earlier date than their own (for example the Ethereum white paper
# opens by mentioning Bitcoin's January 2009 launch). Keyed by file name; the About page says years are estimates.
YEAR_OVERRIDE = {
    "Ethereum_white_paper-vitalik-buterin.pdf": 2014,
}

# Shadw packs the checkout into ustar archives, which cannot hold a file name over 100 bytes, so two long names were
# shortened. Titles are still looked up by the original name. Keyed by the current file name.
ORIGINAL_NAME = {
    "Ethereum_white_paper-vitalik-buterin.pdf": "Ethereum_white_paper-a_next_generation_smart_contract_and_decentralized_application_platform-vitalik-buterin.pdf",
    "An Ultra-low Latency and Failure Resilient Distributed File System.pdf": "An Ultra-low Latency and Failure Resilient Distributed File System for Shared Storage Cloud Database.pdf",
}
