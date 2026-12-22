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

# Directed networks

Added for EXP-9. An arrow $i\to j$ means that $j$ hears $i$, and $A_{ij}$ counts it. There are no loops. A **sink** is a person whom nobody
hears. Let $R$ be the set of the others. For a finite directed graph (REF-008, Theorem 3.1)

$$K_0(C^*(E))\cong\operatorname{coker}\big(B:\mathbb Z^{R}\to\mathbb Z^{n}\big),\qquad K_1(C^*(E))\cong\ker B,\qquad
B=(I-A^{T})|_{\mathbb Z^R}.$$

The sign of $B$ does not change the groups. The ranks satisfy $\operatorname{rank}K_0-\operatorname{rank}K_1=n-|R|$, the number of sinks. So with sinks $K_1$ is not
a copy of $K_0$, and both ranks are given to the model with K-theory.

## THM-23. Size and volume

**Statement.** Let $B$ be a nonzero integer $n\times m$ matrix of rank $r$ and let $\operatorname{vol}B$ be the product of its nonzero
singular values. Let $\operatorname{covol}(L)=\sqrt{\det(N^TN)}$ for a lattice $L$ with basis $N$, and $\operatorname{covol}(0)=1$. Then

$$\operatorname{vol}B=|\operatorname{tors}\operatorname{coker}B|\cdot\operatorname{covol}(\ker B\cap\mathbb Z^m)\cdot\operatorname{covol}(\ker B^{T}\cap\mathbb Z^n).$$

**Proof.** Let $M\subset\mathbb Z^n$ be the integer points of the rational column space of $B$, and $M'\subset\mathbb Z^m$ those of its row space. Both are direct summands of rank
$r$. The $r$-th compound matrix $C_r(B)$ has rank one, its columns are multiples of the vector $p$ of maximal minors of a basis of $M$, and its rows are multiples
of the corresponding vector $q$ of $M'$. Both vectors are primitive, so $C_r(B)=c\,pq^T$ with $c$ an integer, and $|c|$ is the greatest common divisor of the
entries, that is $d_1\cdots d_r=|\operatorname{tors}\operatorname{coker}B|$. The singular values of $C_r(B)$ are the products of $r$ singular values of $B$, and only one is
not zero. So $\operatorname{vol}B=|c|\,|p|\,|q|$. By Cauchy and Binet $|p|=\operatorname{covol}(M)$ and $|q|=\operatorname{covol}(M')$. A primitive lattice and the integer points of its
orthogonal space have equal covolume, and those spaces are $\ker B^T$ and $\ker B$. $\square$

**Consequence.** Without sinks and with $\det B\ne0$ both kernels are zero and $|K_0|=\operatorname{vol}B=|\det(I-A)|$: the size is classic, as in THM-1. So `log_volume`
belongs to the classic measures of directed networks. In the other cases the size of the torsion is not a function of the
singular values alone and stays with K-theory, which favours it.

## THM-22. A rule in which $K_0$ must count

Consider an artificial rule, over the integers modulo a prime $p$: $x_i(t+1)=b_i+\sum_{j\in N(i)}x_j(t)$, with a constant push $b_i$ from outside. For $p=2$ a person shares when the
number of sharing contacts plus the push is odd.

**Statement.** Without sinks, let $f$ be the free rank of $K_0$ and $r_p$ the number of torsion factors divisible by $p$. A state that stands still exists for a fraction $p^{-(f+r_p)}$ of
all pushes $b$. When one exists, there are exactly $p^{\,f+r_p}$.

**Proof.** States that stand still solve $(I-A^T)x=b$ over $\mathbb F_p$. The image has codimension $\dim\operatorname{coker}(I-A^T)\otimes\mathbb F_p=\dim K_0\otimes\mathbb F_p=f+r_p$, because
tensoring with $\mathbb F_p$ preserves cokernels. For a square matrix the kernel has the same dimension. $\square$

So the shape of $K_0$ is exactly what decides here. The threshold rule is not linear, and this proof says nothing about it. We know no theorem that links $K_0$ to
threshold spreading. EXP-9 uses the parity rule to check that the instrument can see K-theory where it does count.

| ID | Statement | Proof | Checks | Review |
|---|---|---|---|---|
| THM-22 | Parity rule | Complete, elementary | All states of 60 small networks | Self-review |
| THM-23 | Size and volume | Complete | 200 small directed graphs, second program | Self-review |

Neither is claimed as new or formalized in Lean.
