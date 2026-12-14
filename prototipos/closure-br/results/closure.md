# Closure with Brazil's 2015 data

Baseline: the IBGE 2015 structure as it is (no replacement moved into the cost of goods, φ = 0), reserve fund 4% of labour, median income equal to the mean (μ = 1), N/E = population / employed persons, Mínimos = public health, education and social assistance plus NPISH consumption, ΔS = 0. B = b × median income, read gross or net of d. The median income μ and the N/E basis enter the formulas only as μ·N/E, so their sensitivity rows move the same lever.

On the costs it leaves out, d is a lower bound: care by entitlement, the age and disability supplements of B and paid study hours are paid by d but have no line in the 2015 final demand (the "paid non-production labour" and "B supplements" rows show their effect). On replacement the baseline is an upper estimate: it counts all of gross fixed capital formation as common-fund investment (φ = 0), while Algoritmos §2 puts replacement inside the cost of goods; the "replacement" rows, a lower μ and occupations as E lower d, and "all favourable combined" applies them all at once. Employment is 2015's (2.235 residents per employed person) except in the "employment" rows, where more people work, the common uses keep their 2015 size and the extra labour goes to individual consumption.

## Baseline

| b | d (gross reading) | net burden, median worker | d (net reading) | net burden, median worker | average burden |
|---|---|---|---|---|---|
| 0.0 | 0.406 | 0.406 | 0.406 | 0.406 | 0.406 |
| 0.1 | 0.629 | 0.529 | 0.514 | 0.466 | 0.406 |
| 0.2 | 0.853 | 0.653 | 0.589 | 0.507 | 0.406 |
| 0.3 | 1.076 (invalid: d ≥ 1) | 0.776 | 0.644 | 0.538 | 0.406 |
| 0.4 | 1.300 (invalid: d ≥ 1) | 0.900 | 0.686 | 0.561 | 0.406 |
| 0.5 | 1.523 (invalid: d ≥ 1) | 1.023 | 0.719 | 0.579 | 0.406 |
| 0.6 | 1.747 (invalid: d ≥ 1) | 1.147 | 0.746 | 0.594 | 0.406 |

## Sensitivity at b = 0.3

On the costs it leaves out, d is a lower bound: care by entitlement, the age and disability supplements of B and paid study hours are paid by d but have no line in the 2015 final demand (the "paid non-production labour" and "B supplements" rows show their effect). On replacement the baseline is an upper estimate: it counts all of gross fixed capital formation as common-fund investment (φ = 0), while Algoritmos §2 puts replacement inside the cost of goods; the "replacement" rows, a lower μ and occupations as E lower d, and "all favourable combined" applies them all at once. Employment is 2015's (2.235 residents per employed person) except in the "employment" rows, where more people work, the common uses keep their 2015 size and the extra labour goes to individual consumption.

| scenario | f | d (gross) | net burden, median worker (gross) | d (net) | net burden, median worker (net) | average burden |
|---|---|---|---|---|---|---|
| baseline | 0.406 | 1.076 (invalid: d ≥ 1) | 0.776 | 0.644 | 0.538 | 0.406 |
| median income 0.9 of mean | 0.406 | 1.009 (invalid: d ≥ 1) | 0.709 | 0.630 | 0.518 | 0.406 |
| median income 1.1 of mean | 0.406 | 1.143 (invalid: d ≥ 1) | 0.843 | 0.658 | 0.556 | 0.406 |
| N/E with occupations as E | 0.406 | 1.008 (invalid: d ≥ 1) | 0.708 | 0.629 | 0.518 | 0.406 |
| replacement 0.3 spread | 0.366 | 1.036 (invalid: d ≥ 1) | 0.736 | 0.620 | 0.507 | 0.366 |
| replacement 0.5 spread | 0.336 | 1.007 (invalid: d ≥ 1) | 0.707 | 0.603 | 0.484 | 0.336 |
| replacement 0.7 spread | 0.304 | 0.975 | 0.675 | 0.583 | 0.459 | 0.304 |
| replacement 0.3 limit | 0.347 | 1.017 (invalid: d ≥ 1) | 0.717 | 0.609 | 0.492 | 0.347 |
| replacement 0.5 limit | 0.307 | 0.978 | 0.678 | 0.585 | 0.461 | 0.307 |
| replacement 0.7 limit | 0.268 | 0.938 | 0.638 | 0.562 | 0.430 | 0.268 |
| private health and education in Mínimos | 0.463 | 1.134 (invalid: d ≥ 1) | 0.834 | 0.679 | 0.582 | 0.463 |
| reserve 3% | 0.396 | 1.066 (invalid: d ≥ 1) | 0.766 | 0.638 | 0.530 | 0.396 |
| reserve 5% | 0.416 | 1.086 (invalid: d ≥ 1) | 0.786 | 0.650 | 0.545 | 0.416 |
| paid non-production labour 5% of L | 0.406 | 1.105 (invalid: d ≥ 1) | 0.805 | 0.661 | 0.560 | 0.434 |
| paid non-production labour 10% of L | 0.406 | 1.130 (invalid: d ≥ 1) | 0.830 | 0.677 | 0.580 | 0.460 |
| paid non-production labour 15% of L | 0.406 | 1.154 (invalid: d ≥ 1) | 0.854 | 0.691 | 0.598 | 0.483 |
| B supplements +10% of B·N | 0.406 | 1.143 (invalid: d ≥ 1) | 0.843 | 0.658 | 0.556 | 0.406 |
| B supplements +20% of B·N | 0.406 | 1.211 (invalid: d ≥ 1) | 0.911 | 0.671 | 0.572 | 0.406 |
| all favourable combined | 0.258 | 0.799 | 0.499 | 0.518 | 0.374 | 0.258 |
| employment N/E 2.0 | 0.367 | 0.967 | 0.667 | 0.605 | 0.486 | 0.367 |
| employment N/E 1.8 | 0.335 | 0.875 | 0.575 | 0.568 | 0.438 | 0.335 |
| employment N/E 1.6 | 0.302 | 0.782 | 0.482 | 0.528 | 0.387 | 0.302 |
| all favourable, employment N/E 1.8 | 0.213 | 0.699 | 0.399 | 0.471 | 0.312 | 0.213 |
| all favourable, employment N/E 1.6 | 0.193 | 0.625 | 0.325 | 0.436 | 0.267 | 0.193 |

## Sensitivity at b = 0.5

On the costs it leaves out, d is a lower bound: care by entitlement, the age and disability supplements of B and paid study hours are paid by d but have no line in the 2015 final demand (the "paid non-production labour" and "B supplements" rows show their effect). On replacement the baseline is an upper estimate: it counts all of gross fixed capital formation as common-fund investment (φ = 0), while Algoritmos §2 puts replacement inside the cost of goods; the "replacement" rows, a lower μ and occupations as E lower d, and "all favourable combined" applies them all at once. Employment is 2015's (2.235 residents per employed person) except in the "employment" rows, where more people work, the common uses keep their 2015 size and the extra labour goes to individual consumption.

| scenario | f | d (gross) | net burden, median worker (gross) | d (net) | net burden, median worker (net) | average burden |
|---|---|---|---|---|---|---|
| baseline | 0.406 | 1.523 (invalid: d ≥ 1) | 1.023 | 0.719 | 0.579 | 0.406 |
| median income 0.9 of mean | 0.406 | 1.412 (invalid: d ≥ 1) | 0.912 | 0.704 | 0.556 | 0.406 |
| median income 1.1 of mean | 0.406 | 1.635 (invalid: d ≥ 1) | 1.135 | 0.734 | 0.600 | 0.406 |
| N/E with occupations as E | 0.406 | 1.409 (invalid: d ≥ 1) | 0.909 | 0.703 | 0.555 | 0.406 |
| replacement 0.3 spread | 0.366 | 1.483 (invalid: d ≥ 1) | 0.983 | 0.701 | 0.551 | 0.366 |
| replacement 0.5 spread | 0.336 | 1.454 (invalid: d ≥ 1) | 0.954 | 0.687 | 0.530 | 0.336 |
| replacement 0.7 spread | 0.304 | 1.422 (invalid: d ≥ 1) | 0.922 | 0.671 | 0.507 | 0.304 |
| replacement 0.3 limit | 0.347 | 1.464 (invalid: d ≥ 1) | 0.964 | 0.691 | 0.537 | 0.347 |
| replacement 0.5 limit | 0.307 | 1.425 (invalid: d ≥ 1) | 0.925 | 0.673 | 0.509 | 0.307 |
| replacement 0.7 limit | 0.268 | 1.385 (invalid: d ≥ 1) | 0.885 | 0.654 | 0.481 | 0.268 |
| private health and education in Mínimos | 0.463 | 1.581 (invalid: d ≥ 1) | 1.081 | 0.747 | 0.620 | 0.463 |
| reserve 3% | 0.396 | 1.513 (invalid: d ≥ 1) | 1.013 | 0.715 | 0.572 | 0.396 |
| reserve 5% | 0.416 | 1.533 (invalid: d ≥ 1) | 1.033 | 0.724 | 0.586 | 0.416 |
| paid non-production labour 5% of L | 0.406 | 1.552 (invalid: d ≥ 1) | 1.052 | 0.733 | 0.599 | 0.434 |
| paid non-production labour 10% of L | 0.406 | 1.577 (invalid: d ≥ 1) | 1.077 | 0.745 | 0.617 | 0.460 |
| paid non-production labour 15% of L | 0.406 | 1.601 (invalid: d ≥ 1) | 1.101 | 0.756 | 0.634 | 0.483 |
| B supplements +10% of B·N | 0.406 | 1.635 (invalid: d ≥ 1) | 1.135 | 0.734 | 0.600 | 0.406 |
| B supplements +20% of B·N | 0.406 | 1.747 (invalid: d ≥ 1) | 1.247 | 0.746 | 0.619 | 0.406 |
| all favourable combined | 0.258 | 1.160 (invalid: d ≥ 1) | 0.660 | 0.610 | 0.415 | 0.258 |
| employment N/E 2.0 | 0.367 | 1.367 (invalid: d ≥ 1) | 0.867 | 0.684 | 0.526 | 0.367 |
| employment N/E 1.8 | 0.335 | 1.235 (invalid: d ≥ 1) | 0.735 | 0.650 | 0.475 | 0.335 |
| employment N/E 1.6 | 0.302 | 1.102 (invalid: d ≥ 1) | 0.602 | 0.612 | 0.418 | 0.302 |
| all favourable, employment N/E 1.8 | 0.213 | 1.023 (invalid: d ≥ 1) | 0.523 | 0.565 | 0.348 | 0.213 |
| all favourable, employment N/E 1.6 | 0.193 | 0.913 | 0.413 | 0.531 | 0.296 | 0.193 |
