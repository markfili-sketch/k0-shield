# K-theory of a network

Conventions: $G$ is a finite simple undirected graph with $n$ nodes and no isolated node,
$A$ its adjacency matrix (symmetric), $B=I-A$. All groups are abelian and written additively.

## Definition used here

Replace every tie by two opposite arrows. The directed graph $E$ is finite and has no
sinks. For its graph $C^*$-algebra (known result, [REF-001, REF-002](../literature/references.bib))

$$K_0(C^*(E))\cong\operatorname{coker}(I-A^{T}:\mathbb Z^n\to\mathbb Z^n),\qquad
K_1(C^*(E))\cong\ker(I-A^{T}).$$

Here $A^T=A$. This is operator K-theory of a $C^*$-algebra. It is not the algebraic $K_0$ of a ring of
functions on the network, and it is not the topological K-theory of a space.

Integer row and column operations bring $B$ to its Smith normal form
$\operatorname{diag}(d_1,\dots,d_r,0,\dots,0)$ with $d_1\mid d_2\mid\dots\mid d_r$, so

$$K_0\cong\mathbb Z^{\,n-r}\oplus\bigoplus_{i=1}^{r}\mathbb Z/d_i,\qquad K_1\cong\mathbb Z^{\,n-r}.$$

$K_1$ therefore adds nothing to $K_0$ as a predictor.

## THM-1. The size of the torsion is spectral

**Statement.** If $\det B\neq0$, then $K_0$ is finite and

$$|K_0|=|\det(I-A)|=\prod_{i=1}^{n}|1-\lambda_i|,$$

where $\lambda_i$ are the eigenvalues of $A$.

**Proof.** Write $D=PBQ$ with $P,Q$ integer matrices of determinant $\pm1$ and $D$ the Smith
form. Then $\operatorname{coker}B\cong\operatorname{coker}D$ and $|\det B|=|\det D|=\prod d_i$. No $d_i$ is
zero, so the cokernel is $\bigoplus\mathbb Z/d_i$, of order $\prod d_i$. The last equality is the determinant as a
product of eigenvalues. $\square$

**Consequence.** On such networks the logarithm of the torsion order is a classic spectral
measure. If only a model "with K-theory" had it, that model could win without any merit of
K-theory. We give it to both.

## THM-2. When the determinant is zero

**Statement.** Let $B$ be a symmetric integer matrix of rank $r$, let $L=\ker B\cap\mathbb Z^n$, and let $N$ be a matrix whose
columns are a basis of $L$. Let $\operatorname{pdet}B$ be the product of the nonzero eigenvalues. Then

$$|\operatorname{pdet}B|=|\operatorname{tors}\operatorname{coker}B|\cdot\det(N^{T}N).$$

**Proof.** Let $M=L^{\perp}\cap\mathbb Z^n$, a direct summand of $\mathbb Z^n$ of rank $r$. Since $B$ is
symmetric, its image lies in $M$ and has finite index there. $\mathbb Z^n/M$ is free, so
$\operatorname{tors}\operatorname{coker}B=M/B\mathbb Z^n$. Take the $r$-th compound matrix
$C_r(B)$, whose entries are the $r\times r$ minors. It has rank one and is symmetric. Its row and column
spaces are spanned by the vector $p$ of maximal minors of a basis of $M$, which is primitive because $M$ is a
summand. So $C_r(B)=c\,pp^{T}$ with $c$ an integer. The greatest common divisor of the entries
is $|c|$, and it equals $d_1\cdots d_r=|\operatorname{tors}\operatorname{coker}B|$. The trace of $C_r(B)$ is the $r$-th elementary
symmetric function of the eigenvalues, that is $\operatorname{pdet}B$. Hence $|\operatorname{pdet}B|=|c|\,|p|^2$. By Cauchy and Binet, $|p|^2$ is the
squared volume of $M$. A primitive lattice and its orthogonal one have equal volume, so $|p|^2=\det(N^TN)$. $\square$

So with a kernel the spectrum fixes the order only up to the shape of the kernel. For $r=n$,
$N$ is empty and THM-2 becomes THM-1.

## LEM-3. Equal degrees force a constant part

**Statement.** If every node has degree $d$, then $K_0$ maps onto $\mathbb Z/(d-1)$. In networks with eight
ties per person, $\mathbb Z/7$ is always a quotient.

**Proof.** Let $s:\mathbb Z^n\to\mathbb Z$ add the coordinates. Every column of $B$ sums to $1-d$, so $s(Bx)=(1-d)s(x)$.
Hence $s$ induces $\operatorname{coker}B\to\mathbb Z/(d-1)$, and it is onto because $s$ is. $\square$

Also, the largest eigenvalue of $A$ is $d$, so quantities that depend only on it, such as the critical
inverse temperature $\ln d$ of the standard dynamics on the algebra, are the same for all these networks.

## What $K_0$ can still add

Two graphs can have equal spectrum and different $K_0$, because the *shape* of the group (number of factors,
primes) is not spectral. EXP-1 tests whether that shape helps to predict spreading.

One limit holds without any experiment. $K_0$ belongs to the network and does not see who
starts. In a ring of four people with threshold 2, two neighbours stay two, while two opposite people reach everybody.
Same network, same $K_0$, opposite outcomes.

## State

| ID | Statement | Proof | Checks | Review |
|---|---|---|---|---|
| THM-1 | Order of the torsion | Complete, standard | All networks of EXP-1, second program | Self-review |
| THM-2 | Case with a kernel | Complete | All connected graphs with at most 7 nodes | Self-review |
| LEM-3 | Quotient $\mathbb Z/(d-1)$ | Complete | EXP-1, regular families | Self-review |

None of these is claimed as new. None is formalized in Lean.
