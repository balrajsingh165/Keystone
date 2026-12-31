// SPDX-License-Identifier: MIT
pragma solidity 0.8.28;

contract Vault {
    address owner;

    function withdraw() external {
        // ruleid: sol-003-no-tx-origin
        require(tx.origin == owner, "not owner");
        // ok: sol-003-no-tx-origin
        require(msg.sender == owner, "not owner");
    }
}
