// SPDX-License-Identifier: MIT
pragma solidity 0.8.28;

contract Router {
    function forward(address target, bytes calldata data) external {
        // ruleid: sol-004-no-delegatecall
        target.delegatecall(data);
        // ok: sol-004-no-delegatecall
        target.call(data);
    }
}
