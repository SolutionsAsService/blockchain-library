
<a href="https://www.linkedin.com/in/bellajbadr/">
    <img src="https://img.shields.io/badge/Support-Recommend%2FEndorse%20me%20on%20Linkedin-blue?style=for-the-badge&logo=linkedin" alt="Endorse me on LinkedIn" /></a>
    
# Blockchain and cryptocurrency Library:
Collection of useful documents about Bitcoin, Ethereum, blockchain technologies and distributed system.
## Browse the library

**[blockchain.shadw.app](https://blockchain.shadw.app)** is a searchable front end for the 335 papers in this repository: filter by topic, estimated year and length, sort, or press Random paper. Each paper opens in a PDF viewer straight from this repository, or downloads from GitHub. The site is static: it holds a catalogue (`site/data/papers.json`) and loads the PDFs from `raw.githubusercontent.com`.

## What is where

| Folder | Holds |
|---|---|
| `papers/<topic>/` | 335 PDFs in nine topics: bitcoin, consensus, ethereum, foundations, industry, platforms, privacy, scaling, security |
| `papers/_duplicates/` | 18 byte-identical copies of papers kept elsewhere, so nothing was deleted |
| `slides/`, `code/`, `images/`, `extras/` | the four slide decks, the code snippets, the chart image and one partial download |
| `site/` | the built site (committed, so the host needs no build) |
| `_src/` | the generators: `organize.py`, `index.py` (reads the PDFs into `catalogue.json`), `build.py` (writes `site/`), `check.py` |

Topics, titles and years are worked out from the PDF text and file names, with a few hand corrections in `_src/topics.py`; years are estimates, shown as "c. YYYY". Each topic page prints a root hash of its PDFs, and the About page gives the shell command that reproduces it.

To rebuild after adding a PDF to `papers/<topic>/`:

```sh
python3 _src/index.py && python3 _src/build.py && python3 _src/check.py
```

The papers belong to their authors; this is a reading list, not a licence.

## To contribute
Contribution are always welcome and recommended! Here is how:

 * Fork the repository (https://help.github.com/articles/fork-a-repo/).
 * Clone to your machine git clone https://github.com/YOUR_USERNAME/Blockchain.git
 * Make your changes
 * Create a pull request

## Blockchain Books
Blockchain By Example =>https://www.packtpub.com/big-data-and-business-intelligence/blockchain-example

![https://www.packtpub.com/big-data-and-business-intelligence/blockchain-example](https://d1ldz4te4covpm.cloudfront.net/sites/default/files/imagecache/ppv4_main_book_cover/B08754.png)


## Related repositories and sources

**Intro to consensus mechanisms**
https://thomasvilhena.com/2020/10/a-review-of-consensus-protocols<br>
**Excellent serie of Bitcoin article for developers**

https://davidederosa.com/basic-blockchain-programming/

**Academic publications about Bitcoin and Blockchain technology**
https://cdecker.github.io/btcresearch/#2017

**Evolution of Smart Contract Security in the Ethereum Ecosystem**
https://blog.zeppelinos.org/evolution-of-smart-contract-security-in-the-ethereum-ecosystem/

**A list of Ethereum events** :
https://github.com/genesisdotre/awesome-ethereum-events

**A list of Smart contracts Platforms**:
https://github.com/Overtorment/awesome-smart-contracts

##  ACADEMIC PUBLICATIONS : Bitcoin, Ethereum, Blockchain
https://blockchainlibrary.org/category/academic-publications/

##  All about Zero-Knowledge Proofs
https://zkp.science/

## Ethereum forum for researchers
https://ethresear.ch

## Videos:
**Byzantine Paxos**
https://www.youtube.com/watch?v=XnfAZHkyOy4

## Donation :

    BTC: 1LzZUVcRuRakhd1vPJK4U9DgeYHD9ht1SL
    ETH: 0xF15b0D353CEB13806D037f5b0165c8480b37e43b



## miscellaneous (Links & tools) :
**Ethereum conferences**
https://davidburela.wordpress.com/category/blockchain/
**Beigepaper**
A rewrite of the Yellowpaper in non-Yellowpaper syntax.
https://github.com/chronaeon/beigepaper

**A curated list of awesome Ethereum security references**
https://github.com/trailofbits/awesome-ethereum-security

**Azure Blockchain hands-on lab step-by-step**
https://github.com/Microsoft/MCW-Azure-Blockchain/tree/master/Hands-on%20lab

**Principles of Distributed Computing (lecture collection)** 
https://disco.ethz.ch/courses/podc_allstars/

**Analyzing Cryptocurrency Markets Using Python**
https://blog-patricktriest-com.cdn.ampproject.org/c/s/blog.patricktriest.com/analyzing-cryptocurrencies-python/amp/

**Gekko** Define your own trading strategy and Gekko will take care of everything else.*
https://gekko.wizb.it/

**OSTIA** : Ostia is a cryptocurrency trading platform that allows you to run algorithmic trading strategies across all major exchanges*
https://github.com/adamalawrence/Ostia

**market arbitrage**
https://data.bitcoinity.org/markets/arbitrage/USD

**Prediction: Bitcoin Price Variation**
https://github.com/satvikshetty04/Predicting-Bitcoin-Price-Variations

**Predicting Bitcoin Price Variations using Bayesian Regression**
https://github.com/intellectape/Predicting-Bitcoin-Price-Variations-using-Bayesian-Regression

**Cryptocurrency Analysis with Python**
https://romanorac.github.io/cryptocurrency/analysis/2017/12/29/cryptocurrency-analysis-with-python-part3.html

**Blackbird Bitcoin Arbitrage**: a C++ trading system*
https://github.com/butor/blackbird/blob/master/README.md

**Cuckoo Cycle** the first graph-theoretic proof-of-work
https://github.com/tromp/cuckoo

**DeOS** Decentralized Operating System https://github.com/desantisinc/deoscore

**Tribeca** A high frequency, market making cryptocurrency trading platform in node.js
https://github.com/michaelgrosner/tribeca
